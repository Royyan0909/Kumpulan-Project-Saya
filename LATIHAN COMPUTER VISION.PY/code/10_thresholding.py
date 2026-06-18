import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")
img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

_, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
_, otsu = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
adaptive = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                 cv2.THRESH_BINARY, 11, 2)

cv2.imshow("Asli", img)
cv2.imshow("Binary Threshold", binary)
cv2.imshow("Otsu Threshold", otsu)
cv2.imshow("Adaptive Threshold", adaptive)
cv2.waitKey(0)
cv2.destroyAllWindows()
