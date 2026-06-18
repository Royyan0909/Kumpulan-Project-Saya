import cv2


def nothing(x):
    pass


cv2.namedWindow('Video')
cv2.createTrackbar('Brightness', 'Video', 50, 100, nothing)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    brightness = cv2.getTrackbarPos('Brightness', 'Video')
    frame = cv2.convertScaleAbs(frame, alpha=1, beta=brightness - 50)
    cv2.imshow('Video', frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
