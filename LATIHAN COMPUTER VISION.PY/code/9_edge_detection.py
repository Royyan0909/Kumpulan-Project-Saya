import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")
img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

edges = cv2.Canny(img, 100, 200)

cv2.imshow("Grayscale", img)
cv2.imshow("Canny Edge", edges)
cv2.waitKey(0)
cv2.destroyAllWindows()
