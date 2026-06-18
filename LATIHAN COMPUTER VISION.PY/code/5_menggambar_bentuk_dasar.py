import cv2
import numpy as np

img = np.zeros((400, 400, 3), dtype=np.uint8)

cv2.line(img, (50, 50), (350, 50), (255, 0, 0), 3)
cv2.rectangle(img, (50, 100), (350, 200), (0, 255, 0), 2)
cv2.circle(img, (200, 300), 50, (0, 0, 255), -1)
cv2.putText(img, "OpenCV!", (100, 390),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

cv2.imshow("Gambar Bentuk", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
