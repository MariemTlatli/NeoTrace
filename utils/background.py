# utils/background.py
import cv2
import numpy as np

def apply_background(canvas, bg_color, opacity):
    """
    Applique un fond coloré avec opacité
    """
    h, w, _ = canvas.shape
    background = np.full((h, w, 3), bg_color, dtype=np.uint8)
    # Fusion : fond + dessin
    combined = cv2.addWeighted(background, opacity, canvas, 1 - opacity + 0.1, 0)
    return combined