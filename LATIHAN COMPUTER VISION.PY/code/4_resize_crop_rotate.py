import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")

img = cv2.imread(img_path)

if img is None:
    print("Gambar tidak ditemukan")
    exit()

resized = cv2.resize(img, (300, 300))
cropped = img[50:200, 100:300]
rotated = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)

cv2.imshow("Resized", resized)
cv2.imshow("Cropped", cropped)
cv2.imshow("Rotated", rotated)
cv2.waitKey(0)
cv2.destroyAllWindows()
