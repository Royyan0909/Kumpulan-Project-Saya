import cv2
from datetime import datetime

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    now = datetime.now().strftime('%H:%M:%S')
    cv2.putText(frame, now, (10, 470),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    cv2.imshow("Timestamp", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
