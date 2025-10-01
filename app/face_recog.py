import face_recognition, numpy as np
from .enroll_store import get_encoding
from .config import FACE_TOLERANCE, CAMERA_INDEX, CAPTURE_TIMEOUT_S
import time, cv2

def verify_student_face(student_id) -> bool:
    target = get_encoding(student_id)
    if not target:
        return False
    target = np.array(target)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("[FACE] Camera not available")
        return False

    t0 = time.time()
    ok = False
    try:
        while time.time() - t0 < CAPTURE_TIMEOUT_S:
            ret, frame = cap.read()
            if not ret:
                continue
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb, model="hog")
            if not boxes:
                continue
            encs = face_recognition.face_encodings(rgb, boxes)
            for enc in encs:
                dist = face_recognition.face_distance([target], enc)[0]
                if dist <= FACE_TOLERANCE:
                    ok = True
                    break
            if ok:
                break
    finally:
        cap.release()
    return ok
