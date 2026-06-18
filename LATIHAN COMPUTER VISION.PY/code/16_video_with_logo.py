import cv2
import numpy as np
import os

cap = cv2.VideoCapture(0)

# Path logo
base_dir = os.path.dirname(os.path.abspath(__file__))
logo_path = os.path.join(base_dir, 'gambar', 'logo.png')

# Baca gambar dengan alpha channel
logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)  # BGRA
if logo is None:
    print("Logo tidak ditemukan!")
    exit()

# Resize logo agar tidak terlalu besar
logo = cv2.resize(logo, (100, 100))  # bebas ukuran

# Pisahkan channel
b, g, r, a = cv2.split(logo)
overlay_color = cv2.merge((b, g, r))
mask = cv2.merge((a, a, a)) / 255.0  # Normalisasi alpha ke 0.0–1.0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = overlay_color.shape[:2]

    roi = frame[0:h, 0:w]

    # Blending berdasarkan alpha
    blended = (overlay_color * mask + roi * (1 - mask)).astype(np.uint8)
    frame[0:h, 0:w] = blended

    cv2.imshow("Logo Transparan", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
