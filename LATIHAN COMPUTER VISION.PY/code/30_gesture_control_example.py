# Buat gestur ibu jari dan telunjuk di dekatkan

import cv2
import mediapipe as mp

cap = cv2.VideoCapture(0)
hands = mp.solutions.hands.Hands()
draw = mp.solutions.drawing_utils

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            lm = hand_landmarks.landmark
            h, w, _ = frame.shape
            x1, y1 = int(lm[4].x * w), int(lm[4].y * h)  # Ibu jari
            x2, y2 = int(lm[8].x * w), int(lm[8].y * h)  # Telunjuk
            distance = ((x2 - x1)**2 + (y2 - y1)**2) ** 0.5

            if distance < 50:
                cv2.putText(frame, "Gesture: Jempol & Telunjuk dekat",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            draw.draw_landmarks(frame, hand_landmarks,
                                mp.solutions.hands.HAND_CONNECTIONS)

    cv2.imshow("Gesture Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
