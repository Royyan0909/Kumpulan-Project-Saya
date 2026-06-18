import cv2
import numpy as np
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")

img = cv2.imread(img_path)

roi = img[50:150, 100:200]

hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
lower_blue = np.array([100, 50, 50])
upper_blue = np.array([140, 255, 255])
mask = cv2.inRange(hsv, lower_blue, upper_blue)
hasil = cv2.bitwise_and(img, img, mask=mask)

cv2.imshow("ROI", roi)
cv2.imshow("Masking Biru", hasil)
cv2.waitKey(0)
cv2.destroyAllWindows()
