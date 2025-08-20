# utils/history.py
import numpy as np

def save_state(canvas, history, max_size=10):
    """Sauvegarde l'état du canevas"""
    if len(history) == 0 or not np.array_equal(history[-1], canvas):
        history.append(canvas.copy())
    if len(history) > max_size:
        history.pop(0)

def undo(history, current_canvas):
    """Annuler"""
    if len(history) > 1:
        history.pop()
        return history[-1].copy()
    return current_canvas.copy()

def redo(redo_stack, current_canvas):
    """Rétablir"""
    if redo_stack:
        saved = redo_stack.pop()
        return saved
    return current_canvas