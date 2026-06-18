import cv2
import os

base_path = os.path.dirname(__file__)
output_path = os.path.join(base_path, "hasil", "webcam_frame.jpg")

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Tekan 's' untuk simpan", frame)

    key = cv2.waitKey(1)
    if key == ord('s'):
        cv2.imwrite(output_path, frame)
        print("Gambar disimpan di:", output_path)
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
