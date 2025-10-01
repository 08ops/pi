import time, cv2, face_recognition

def capture_one_encoding(timeout_s=10, camera_index=0):
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print("[ENROLL] camera open failed")
        return None
    t0 = time.time()
    enc_out = None
    try:
        while time.time() - t0 < timeout_s:
            ok, frame = cap.read()
            if not ok:
                continue
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb, model="hog")
            if not boxes:
                continue
            encs = face_recognition.face_encodings(rgb, boxes)
            if encs:
                enc_out = encs[0]
                break
    finally:
        cap.release()
    return enc_out.tolist() if enc_out is not None else None
