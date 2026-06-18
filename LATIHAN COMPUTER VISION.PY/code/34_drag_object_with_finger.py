import cv2
import mediapipe as mp

cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

box_pos = [200, 150]
box_size = 100
dragging = False

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
            index = handLms.landmark[8]
            x, y = int(index.x * w), int(index.y * h)

            if box_pos[0] < x < box_pos[0] + box_size and box_pos[1] < y < box_pos[1] + box_size:
                dragging = True

            if dragging:
                box_pos = [x - box_size//2, y - box_size//2]

    else:
        dragging = False

    cv2.rectangle(frame, tuple(box_pos),
                  (box_pos[0] + box_size, box_pos[1] + box_size), (255, 0, 0), 3)
    cv2.imshow("Drag Kotak Pakai Jari", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
