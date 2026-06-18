import cv2
import numpy as np
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")
img = cv2.imread(img_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(gray, 50, 150)

lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100,
                        minLineLength=100, maxLineGap=10)

output = img.copy()
if lines is not None:
    for line in lines:
        x1, y1, x2, y2 = line[0]
        cv2.line(output, (x1, y1), (x2, y2), (0, 255, 0), 2)

cv2.imshow("Hough Lines", output)
cv2.waitKey(0)
cv2.destroyAllWindows()
