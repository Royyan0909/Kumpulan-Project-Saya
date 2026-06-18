import cv2
import os

base_path = os.path.dirname(__file__)
img_path = os.path.join(base_path, "gambar", "contoh.jpg")
img = cv2.imread(img_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

contours, _ = cv2.findContours(
    thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

for cnt in contours:
    approx = cv2.approxPolyDP(cnt, 0.01*cv2.arcLength(cnt, True), True)
    x, y = approx.ravel()[0], approx.ravel()[1]
    if len(approx) == 3:
        cv2.putText(img, "Segitiga", (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255))
    elif len(approx) == 4:
        cv2.putText(img, "Persegi", (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0))
    elif len(approx) > 10:
        cv2.putText(img, "Lingkaran", (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0))

cv2.imshow("Deteksi Bentuk", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
