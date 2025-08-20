# app.py
import cv2
import numpy as np
import streamlit as st
import time
from camera import detect_hand
from utils.grid import create_grid
from utils.background import apply_background
from button import VirtualButton
from pdf_generator import create_pdf_with_searchable_text
import config

# 🔹 Configuration
st.set_page_config(layout="wide", page_title="MathGestures Pro", page_icon="✍️")

st.markdown("""
    <h1 style='text-align: center; color: #2C3E50; font-size: 36px; font-weight: bold;'>
        ✍️ MathGestures Pro
    </h1>
    <p style='text-align: center; color: #7F8C8D; font-size: 16px;'>
        Dessin gestuel • PDF recherchable • Aucun lag
    </p>
    <hr style='border: 1px solid #BDC3C7;'/>
""", unsafe_allow_html=True)

# 🔹 Initialisation
if 'pages' not in st.session_state:
    st.session_state.pages = [np.zeros((720, 1280, 3), dtype=np.uint8)]
if 'current_page' not in st.session_state:
    st.session_state.current_page = 0
if 'prev_pos' not in st.session_state:
    st.session_state.prev_pos = None
if 'run' not in st.session_state:
    st.session_state.run = False
if 'pdf_data' not in st.session_state:
    st.session_state.pdf_data = None
if 'eraser_mode' not in st.session_state:
    st.session_state.eraser_mode = False
if 'color' not in st.session_state:
    st.session_state.color = (0, 255, 255)
if 'thickness' not in st.session_state:
    st.session_state.thickness = 12
if 'history' not in st.session_state:
    st.session_state.history = [[] for _ in range(len(st.session_state.pages))]
if 'redo_stack' not in st.session_state:
    st.session_state.redo_stack = [[] for _ in range(len(st.session_state.pages))]
if 'buttons' not in st.session_state:
    st.session_state.buttons = None
if 'bg_color' not in st.session_state:
    st.session_state.bg_color = (240, 240, 240)
if 'bg_opacity' not in st.session_state:
    st.session_state.bg_opacity = 0.95
if 'stroke_alpha' not in st.session_state:
    st.session_state.stroke_alpha = 1.0

# 🔹 Fonctions d'historique
def save_state():
    idx = st.session_state.current_page
    hist = st.session_state.history[idx]
    current = st.session_state.pages[idx]
    if len(hist) == 0 or not np.array_equal(hist[-1], current):
        hist.append(current.copy())
    if len(hist) > 10:
        hist.pop(0)
    st.session_state.redo_stack[idx] = []

def undo():
    idx = st.session_state.current_page
    if len(st.session_state.history[idx]) > 1:
        st.session_state.redo_stack[idx].append(st.session_state.history[idx].pop())
        st.session_state.pages[idx] = st.session_state.history[idx][-1].copy()

def redo():
    idx = st.session_state.current_page
    if st.session_state.redo_stack[idx]:
        saved = st.session_state.redo_stack[idx].pop()
        st.session_state.pages[idx] = saved.copy()
        st.session_state.history[idx].append(saved)

# 🔹 Initialisation des boutons
def init_buttons():
    if st.session_state.buttons is not None:
        return st.session_state.buttons

    x_start = 10
    y = config.TOOLBAR_Y
    size = config.BUTTON_SIZE
    spacing = config.BUTTON_SPACING
    buttons = []

    colors = [("Noir", (0,0,0)), ("Rouge", (0,0,255)), ("Jaune", (0,255,255)), ("Vert", (0,255,0)), ("Bleu", (255,0,0))]
    for i, (label, color) in enumerate(colors):
        btn = VirtualButton(x_start + i*(size+spacing), y, size, size, label, "color", color=color)
        btn.color_val = color
        buttons.append(btn)

    buttons.append(VirtualButton(x_start + 5*(size+spacing), y, size, size, "Fine", "thin", (100,100,100)))
    buttons.append(VirtualButton(x_start + 6*(size+spacing), y, size, size, "Épaisse", "thick", (100,100,100)))
    buttons.append(VirtualButton(x_start + 7*(size+spacing), y, size, size, "Gomme", "eraser", (0,200,255)))
    buttons.append(VirtualButton(x_start + 8*(size+spacing), y, size, size, "Annuler", "undo", (150,150,150)))
    buttons.append(VirtualButton(x_start + 9*(size+spacing), y, size, size, "Rétablir", "redo", (150,150,150)))
    buttons.append(VirtualButton(x_start + 10*(size+spacing), y, size, size, "Tout", "clear", (0,0,255)))
    buttons.append(VirtualButton(1100, 20, 160, 70, "PDF", "pdf", (255,0,0)))

    st.session_state.buttons = buttons
    return buttons

# 🔹 Interface
run = st.checkbox("🎥 Démarrer", st.session_state.run)
st.session_state.run = run
frame_placeholder = st.empty()

# 🔹 Sidebar
with st.sidebar:
    st.title("📄 Pages")
    for i in range(len(st.session_state.pages)):
        col1, col2 = st.columns([3, 1])
        col1.button(f"Page {i+1}", key=f"page_{i}", on_click=lambda i=i: st.session_state.update({"current_page": i}))
        if col2.button("❌", key=f"del_{i}") and len(st.session_state.pages) > 1:
            st.session_state.pages.pop(i)
            st.session_state.current_page = max(0, st.session_state.current_page - 1)
            st.rerun()

    if st.button("➕ Nouvelle page"):
        st.session_state.pages.append(np.zeros_like(st.session_state.pages[0]))
        st.session_state.history.append([])
        st.session_state.redo_stack.append([])
        st.session_state.current_page = len(st.session_state.pages) - 1
        st.rerun()

    # 🔹 Contrôle fond
    st.markdown("### 🎨 Fond de page")
    bg_color_hex = st.color_picker("Couleur", "#F0F0F0")
    r = int(bg_color_hex[1:3], 16)
    g = int(bg_color_hex[3:5], 16)
    b = int(bg_color_hex[5:7], 16)
    st.session_state.bg_color = (b, g, r)
    st.session_state.bg_opacity = st.slider("RGBOpacity du fond", 0.0, 1.0, 0.95, 0.05)

    # 🔹 Contrôle trait
    st.markdown("### ✍️ Stylet")
    st.session_state.stroke_alpha = st.slider("RGBOpacity du trait", 0.3, 1.0, 1.0, 0.1)

    st.markdown("---")
    if 'pdf_data' in st.session_state and st.session_state.pdf_data:
        st.download_button("⬇️ Télécharger PDF", st.session_state.pdf_data, "mathgestures.pdf", "application/pdf")
    else:
        st.info("Appuyez sur 'PDF'")

# 🔹 Boucle principale
if st.session_state.run:
    cap = cv2.VideoCapture(0)
    cap.set(3, config.CAMERA_WIDTH)
    cap.set(4, config.CAMERA_HEIGHT)

    buttons = init_buttons()

    while st.session_state.run:
        success, img = cap.read()
        if not success: break
        img = cv2.flip(img, 1)
        h, w, _ = img.shape

        page = st.session_state.pages[st.session_state.current_page]
        grid = create_grid(h, w, 50)
        page_with_grid = cv2.addWeighted(page, 1, grid, 0.3, 0)
        combined = apply_background(page_with_grid, st.session_state.bg_color, st.session_state.bg_opacity)

        for btn in buttons:
            btn.hovered = False

        info = detect_hand(img)
        if info:
            fingers, lmList = info
            for btn in buttons:
                btn.check_hover(lmList)

            clicked_btn = None
            for btn in buttons:
                if btn.check_click(fingers):
                    clicked_btn = btn
                    break

            if clicked_btn:
                save_state()
                if hasattr(clicked_btn, "color_val"):
                    st.session_state.color = clicked_btn.color_val
                    st.session_state.eraser_mode = False
                elif clicked_btn.icon == "thin":
                    st.session_state.thickness = 6
                    st.session_state.eraser_mode = False
                elif clicked_btn.icon == "thick":
                    st.session_state.thickness = 18
                    st.session_state.eraser_mode = False
                elif clicked_btn.icon == "eraser":
                    st.session_state.eraser_mode = not st.session_state.eraser_mode
                elif clicked_btn.icon == "undo":
                    undo()
                elif clicked_btn.icon == "redo":
                    redo()
                elif clicked_btn.icon == "clear":
                    st.session_state.pages[st.session_state.current_page] = np.zeros_like(page)
                elif clicked_btn.icon == "pdf":
                    st.write("🔄 Génération du PDF en cours...")  # Feedback visuel
                    st.session_state.pdf_data = create_pdf_with_searchable_text(st.session_state.pages)
                    st.success("✅ PDF généré ! Cliquez pour télécharger.")
                    st.rerun()
                cv2.putText(img, f"OK: {clicked_btn.label}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                time.sleep(0.3)

            if fingers == [0, 1, 0, 0, 0]:
                current_pos = tuple(map(int, lmList[8][:2]))
                if st.session_state.prev_pos is not None:
                    overlay = page.copy()
                    color = (0, 0, 0) if st.session_state.eraser_mode else st.session_state.color
                    thickness = st.session_state.thickness * 3 if st.session_state.eraser_mode else st.session_state.thickness
                    cv2.line(overlay, st.session_state.prev_pos, current_pos, color, thickness)
                    cv2.addWeighted(overlay, st.session_state.stroke_alpha, page, 1 - st.session_state.stroke_alpha, 0, page)
                st.session_state.prev_pos = current_pos
                st.session_state.pages[st.session_state.current_page] = page
            else:
                st.session_state.prev_pos = None

        for btn in buttons:
            btn.draw(combined)

        img_fusion = cv2.addWeighted(img, 0.7, combined, 0.8, 0)
        frame_placeholder.image(img_fusion, channels="BGR", use_container_width=True)

    cap.release()
else:
    frame_placeholder.info("👉 Cochez 'Démarrer' pour commencer.")