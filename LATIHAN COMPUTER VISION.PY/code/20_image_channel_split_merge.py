import cv2

img = cv2.imread('gambar/contoh.jpg')
b, g, r = cv2.split(img)
merged = cv2.merge((b, g, r))

cv2.imshow("Biru", b)
cv2.imshow("Hijau", g)
cv2.imshow("Merah", r)
cv2.imshow("Gabungan", merged)
cv2.waitKey(0)
cv2.destroyAllWindows()
