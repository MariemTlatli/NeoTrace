# config.py
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
FOND_CLAIR = (240, 240, 240)
# Boutons
BUTTON_SIZE = 70
BUTTON_SPACING = 10
TOOLBAR_Y = 20
# Couleurs (BGR)
COLORS = {
    "black": (0, 0, 0),
    "red": (0, 0, 255),
    "yellow": (0, 255, 255),
    "green": (0, 255, 0),
    "blue": (255, 0, 0)
}

# Épaisseurs
THICKNESSES = {"thin": 6, "thick": 18}

# Boutons (x, y, w, h)
TOOLBAR = {
    "start_x": 10,
    "y": 20,
    "w": 60,
    "h": 60,
    "spacing": 10
}

BUTTONS = {
    "pdf":      {"x": 1100, "y": 20, "w": 160, "h": 60},
    "new_page": {"x": 920, "y": 20, "w": 160, "h": 60},
    "del_page": {"x": 740, "y": 20, "w": 160, "h": 60},
    "preview":  {"x": 560, "y": 20, "w": 160, "h": 60}
}