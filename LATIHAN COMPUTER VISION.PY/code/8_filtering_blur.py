import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")
img = cv2.imread(img_path)

blur = cv2.GaussianBlur(img, (15, 15), 0)
median = cv2.medianBlur(img, 11)
bilateral = cv2.bilateralFilter(img, 15, 75, 75)

cv2.imshow("Asli", img)
cv2.imshow("Gaussian Blur", blur)
cv2.imshow("Median Blur", median)
cv2.imshow("Bilateral Filter", bilateral)
cv2.waitKey(0)
cv2.destroyAllWindows()
