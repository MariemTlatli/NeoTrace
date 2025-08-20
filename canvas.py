# canvas.py
import cv2
import numpy as np

def init_canvas(h, w):
    """Initialise un canevas noir"""
    return np.zeros((h, w, 3), dtype=np.uint8)

def draw_or_erase(info, canvas, prev_pos, color, eraser_mode, grid_spacing):
    """
    Dessine ou efface selon le mode
    """
    fingers, lmList = info
    current_pos = tuple(map(int, lmList[8][:2]))
    thickness_draw = 12
    thickness_erase = int(grid_spacing * 1.8)

    if prev_pos is not None:
        if eraser_mode:
            cv2.line(canvas, prev_pos, current_pos, color=(0, 0, 0), thickness=thickness_erase)
        else:
            cv2.line(canvas, prev_pos, current_pos, color=color, thickness=thickness_draw)
    return current_pos, canvas

def is_in_button(lmList, x, y, w, h):
    """Vérifie si l'index est dans un bouton"""
    idx_x, idx_y = map(int, lmList[8][:2])
    return x < idx_x < x + w and y < idx_y < y + h