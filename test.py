import cv2

for i in range(5):
    cap = cv2.VideoCapture(i)
    print(f"Index {i} without DSHOW: {cap.isOpened()}")
    cap.release()
    
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    print(f"Index {i} with DSHOW: {cap.isOpened()}")
    cap.release()