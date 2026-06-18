import cv2
import mediapipe as mp
import numpy as np

cap = cv2.VideoCapture(0)
mpHands = mp.solutions.hands
hands = mpHands.Hands()
mpDraw = mp.solutions.drawing_utils

canvas = np.zeros((480, 640, 3), dtype=np.uint8)

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    imgRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            x = int(handLms.landmark[8].x * 640)
            y = int(handLms.landmark[8].y * 480)
            cv2.circle(canvas, (x, y), 8, (255, 0, 0), -1)
            mpDraw.draw_landmarks(frame, handLms, mpHands.HAND_CONNECTIONS)

    blend = cv2.addWeighted(frame, 0.5, canvas, 0.5, 0)
    cv2.imshow("Lukis Tangan", blend)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
