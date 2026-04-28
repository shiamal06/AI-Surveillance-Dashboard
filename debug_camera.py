import cv2

def check_camera():
    # Attempt to find the correct index and backend
    for index in [0, 1, 2]:
        print(f"Testing Camera Index {index}...")
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW) # CAP_DSHOW is better for Windows
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✅ CAMERA FOUND AT INDEX {index}")
                cap.release()
                return index
            cap.release()
        print(f"❌ Index {index} failed.")
    return None

if __name__ == "__main__":
    result = check_camera()
    if result is None:
        print("\n🚨 No camera detected. Check Windows Privacy Settings or connections.")