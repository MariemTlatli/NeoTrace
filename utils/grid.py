# utils/grid.py
import cv2
import numpy as np

def create_grid(h, w, spacing=50, color=(200, 200, 200)):
    """
    Crée une grille quadrillée
    :param h: hauteur de l'image
    :param w: largeur de l'image
    :param spacing: espacement entre les lignes (en pixels)
    :param color: couleur de la grille (BGR)
    :return: image de la grille (numpy array)
    """
    grid = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(0, h, spacing):
        cv2.line(grid, (0, i), (w, i), color, 1)
    for j in range(0, w, spacing):
        cv2.line(grid, (j, 0), (j, h), color, 1)
    return grid