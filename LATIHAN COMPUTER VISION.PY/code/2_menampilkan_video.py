import cv2

cap = cv2.VideoCapture(0)  # 0 = webcam utama

if not cap.isOpened():
    print("Gagal membuka webcam")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Live Webcam", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
