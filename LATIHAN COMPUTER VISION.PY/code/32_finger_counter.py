import cv2
import mediapipe as mp

cap = cv2.VideoCapture(0)
hands = mp.solutions.hands.Hands()
mpDraw = mp.solutions.drawing_utils

fingerTips = [4, 8, 12, 16, 20]

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    count = 0
    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            lmList = hand.landmark
            fingers = []

            if lmList[fingerTips[0]].x < lmList[fingerTips[0] - 1].x:  # thumb
                fingers.append(1)
            else:
                fingers.append(0)

            for tip in fingerTips[1:]:
                if lmList[tip].y < lmList[tip - 2].y:
                    fingers.append(1)
                else:
                    fingers.append(0)

            count = fingers.count(1)
            mpDraw.draw_landmarks(
                frame, hand, mp.solutions.hands.HAND_CONNECTIONS)

    cv2.putText(frame, f'Jari Terangkat: {count}', (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
    cv2.imshow("Finger Counter", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
