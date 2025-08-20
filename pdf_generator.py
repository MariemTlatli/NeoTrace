# pdf_generator.py
from fpdf import FPDF
from PIL import Image
import cv2
import numpy as np
import tempfile
import os
import easyocr
import logging

# 🔹 Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 🔹 Charger EasyOCR
try:
    reader = easyocr.Reader(['fr'], gpu=False)  # 'fr' pour français, gpu=False pour CPU
    logger.info("✅ EasyOCR chargé avec succès")
except Exception as e:
    logger.error(f"❌ Échec chargement EasyOCR: {e}")
    reader = None

def preprocess_for_ocr(img_rgb):
    """
    Convertit l'image : trait coloré sur fond foncé → noir sur blanc
    """
    # 🔹 Convertir en niveaux de gris
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    # 🔹 Seuillage : tout ce qui n'est pas noir → blanc
    _, thresh = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)

    # 🔹 Inverser : texte noir sur fond blanc
    inverted = cv2.bitwise_not(thresh)

    # 🔹 Améliorer avec dilatation
    kernel = np.ones((2, 2), np.uint8)
    cleaned = cv2.morphologyEx(inverted, cv2.MORPH_CLOSE, kernel)
    return cleaned

def ocr_on_image(img_rgb):
    if reader is None:
        return []

    try:
        # 🔹 Prétraiter l'image
        img_for_ocr = preprocess_for_ocr(img_rgb)
        
        # 🔹 Appliquer OCR avec EasyOCR
        # detail=1 pour avoir les coordonnées des bounding boxes
        results = reader.readtext(img_for_ocr, detail=1, paragraph=False)
        
        # 🔹 Formater les résultats
        detections = []
        for result in results:
            if len(result) >= 3:
                bbox = result[0]  # Coordonnées du bounding box [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                text = result[1]  # Texte détecté
                confidence = result[2]  # Score de confiance
                logger.info(f"🔍 {text} texte(s) détecté(s)")

                # Filtrer par confiance si nécessaire
                if confidence > 0.3:  # Seuil de confiance minimal
                    detections.append((bbox, text))
        
        logger.info(f"🔍 {len(detections)} texte(s) détecté(s)")
        return detections

    except Exception as e:
        logger.error(f"❌ Erreur EasyOCR: {e}")
        return []

def create_pdf_with_searchable_text(pages):
    if not pages or len(pages) == 0:
        return b""

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    for page_idx, canvas in enumerate(pages):
        img_rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)

        # 🔹 Sauvegarder image
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmpfile:
            Image.fromarray(img_rgb).save(tmpfile.name, format='PNG')
            temp_img_path = tmpfile.name

        # 🔹 Ajouter page
        if page_idx == 0:
            pdf.add_page()
        else:
            pdf.add_page()

        # 🔹 Ajouter image
        try:
            pdf.image(temp_img_path, x=15, w=180)
            logger.info(f"✅ Page {page_idx+1}: image ajoutée")
        except Exception as e:
            logger.error(f"❌ Page {page_idx+1}: échec image: {e}")
            os.unlink(temp_img_path)
            continue

        # 🔹 OCR
        detections = ocr_on_image(img_rgb)
        if not detections:
            logger.info(f"🔍 Page {page_idx+1}: aucun texte détecté")
            os.unlink(temp_img_path)
            continue

        # 🔹 Échelle
        pdf_x, pdf_w = 15, 180
        img_h, img_w = img_rgb.shape[:2]
        scale_x = pdf_w / img_w
        scale_y = pdf_w / img_h
        current_y = pdf.get_y()

        # 🔹 Superposer texte invisible
        for det in detections:
            try:
                bbox, text = det
                
                # Extraire les coordonnées du bounding box
                # Format EasyOCR: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                points = np.array(bbox, dtype=np.float32)
                x_coords = points[:, 0]
                y_coords = points[:, 1]
                
                x1, x2 = min(x_coords), max(x_coords)
                y1, y2 = min(y_coords), max(y_coords)

                # Convertir en coordonnées PDF
                pdf_x_text = pdf_x + x1 * scale_x
                pdf_y_text = current_y + y1 * scale_y
                text_height = (y2 - y1) * scale_y

                # Ajouter le texte invisible (caché mais recherchable)
                with pdf.local_context():
                    pdf.set_text_color(255, 255, 255)  # Blanc (invisible sur fond blanc)
                    font_size = max(6, min(24, text_height * 0.8))
                    pdf.set_font("helvetica", size=font_size)
                    pdf.text(x=pdf_x_text, y=pdf_y_text + font_size * 0.7, txt=text)

            except Exception as e:
                logger.error(f"❌ Échec ajout texte: {e}")
                continue

        os.unlink(temp_img_path)

    # 🔹 Générer PDF
    try:
        # Sauvegarder temporairement
        temp_pdf_path = "temp_output.pdf"
        pdf.output(temp_pdf_path)
        
        # Lire le PDF généré
        with open(temp_pdf_path, 'rb') as f:
            pdf_data = f.read()
        
        # Nettoyer
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
            
        logger.info("✅ PDF généré avec succès")
        return pdf_data
        
    except Exception as e:
        logger.error(f"❌ Échec génération PDF: {e}")
        return b""

# Exemple d'utilisation
if __name__ == "__main__":
    # Test avec une image simple
    test_image = np.ones((300, 400, 3), dtype=np.uint8) * 255  # Image blanche
    cv2.putText(test_image, "Test OCR", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
    
    pages = [test_image]
    pdf_bytes = create_pdf_with_searchable_text(pages)
    
    if pdf_bytes:
        with open("test_output.pdf", "wb") as f:
            f.write(pdf_bytes)
        print("PDF de test créé: test_output.pdf")