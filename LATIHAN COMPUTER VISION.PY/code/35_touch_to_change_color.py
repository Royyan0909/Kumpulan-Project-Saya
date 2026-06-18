import cv2
import mediapipe as mp
import random

cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

box_x, box_y, box_w, box_h = 200, 150, 100, 100
box_color = (255, 0, 0)

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
            index_finger = handLms.landmark[8]
            cx, cy = int(index_finger.x * w), int(index_finger.y * h)

            if box_x < cx < box_x + box_w and box_y < cy < box_y + box_h:
                box_color = (random.randint(0, 255), random.randint(
                    0, 255), random.randint(0, 255))

    cv2.rectangle(frame, (box_x, box_y),
                  (box_x + box_w, box_y + box_h), box_color, -1)
    cv2.imshow("Sentuh Ganti Warna", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
