import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "electric-car.png")

img = cv2.imread(img_path)

if img is None:
    print("Gambar tidak ditemukan:", img_path)
    exit()

cv2.imshow("Gambar Asli", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
