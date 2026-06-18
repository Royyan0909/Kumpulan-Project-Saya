import cv2
import os

# Pastikan folder 'hasil/' tersedia
base_dir = os.path.dirname(os.path.abspath(__file__))
save_dir = os.path.join(base_dir, 'hasil')
os.makedirs(save_dir, exist_ok=True)

cap = cv2.VideoCapture(0)
counter = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Tekan S untuk Simpan", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('s'):
        filename = os.path.join(save_dir, f'frame_{counter}.jpg')
        cv2.imwrite(filename, frame)
        print(f"Disimpan: {filename}")
        counter += 1
    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()
