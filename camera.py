# camera.py
from cvzone.HandTrackingModule import HandDetector

# Charger le détecteur une seule fois
detector = HandDetector(
    staticMode=False,
    maxHands=1,
    modelComplexity=1,
    detectionCon=0.7,
    minTrackCon=0.5
)

def detect_hand(img):
    """
    Détecte la main dans l'image
    Retourne : (fingers, lmList) ou None
    """
    hands, _ = detector.findHands(img, draw=True, flipType=True)
    if hands:
        hand = hands[0]
        fingers = detector.fingersUp(hand)
        lmList = hand["lmList"]
        return fingers, lmList
    return None