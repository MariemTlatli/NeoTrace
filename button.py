# button.py
import cv2
# button.py
import cv2
import numpy as np

class VirtualButton:
    def __init__(self, x, y, w, h, label="", icon=None, color=(100, 100, 100), text_color=(255, 255, 255)):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.label = label
        self.icon = icon  # "color", "thin", "thick", "eraser", "undo", "redo", "clear", "pdf", "new", "del"
        self.color = color
        self.text_color = text_color
        self.hovered = False

    def is_inside(self, x, y):
        return self.x <= x <= self.x + self.w and self.y <= y <= self.y + self.h

    def check_hover(self, lmList):
        if lmList is None:
            self.hovered = False
            return False
        idx_x, idx_y = map(int, lmList[8][:2])
        self.hovered = self.is_inside(idx_x, idx_y)
        return self.hovered

    def check_click(self, fingers):
        return self.hovered and fingers == [0, 1, 1, 0, 0]  # Deux doigts

    def draw_icon(self, canvas):
        cx, cy = self.x + self.w // 2, self.y + self.h // 2
        if self.icon == "color":
            cv2.rectangle(canvas, (cx-10, cy-10), (cx+10, cy+10), self.color, -1)
        elif self.icon == "thin":
            cv2.line(canvas, (cx-15, cy), (cx+15, cy), self.text_color, 2)
        elif self.icon == "thick":
            cv2.line(canvas, (cx-15, cy), (cx+15, cy), self.text_color, 8)
        elif self.icon == "eraser":
            cv2.rectangle(canvas, (cx-15, cy-10), (cx+15, cy+10), (0, 0, 0), -1)
        elif self.icon == "undo":
            cv2.ellipse(canvas, (cx, cy), (15, 15), 20, 0, 300, self.text_color, 2)
            cv2.line(canvas, (cx-10, cy-5), (cx-15, cy), self.text_color, 2)
        elif self.icon == "redo":
            cv2.ellipse(canvas, (cx, cy), (15, 15), -20, 60, 360, self.text_color, 2)
            cv2.line(canvas, (cx+10, cy-5), (cx+15, cy), self.text_color, 2)
        elif self.icon == "clear":
            cv2.line(canvas, (cx-12, cy-12), (cx+12, cy+12), self.text_color, 3)
            cv2.line(canvas, (cx+12, cy-12), (cx-12, cy+12), self.text_color, 3)
        elif self.icon == "pdf":
            cv2.rectangle(canvas, (cx-15, cy-10), (cx+15, cy+10), (255, 255, 255), -1)
            cv2.rectangle(canvas, (cx-15, cy-10), (cx+15, cy+10), (0, 0, 0), 1)
            cv2.putText(canvas, "PDF", (cx-14, cy+5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

    def draw(self, canvas):
        color = (180, 180, 180) if self.hovered else self.color
        cv2.rectangle(canvas, (self.x, self.y), (self.x + self.w, self.y + self.h), color, -1)
        self.draw_icon(canvas)
        if self.label:
            cv2.putText(canvas, self.label, (self.x + 5, self.y + self.h + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.text_color, 1)