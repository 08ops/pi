import threading, time, json
from .config import TOPIC_CONTROL, TOPIC_EVENTS
from app.mqtt_client import build_client, publish
from app.oled_display import msg_idle, msg_scan, msg_face, msg_granted, msg_denied, msg_closed, msg_enrolled_name, msg_granted_name, msg
from app.rfid_reader import read_once
#from .face_recog import verify_student_face
from app.enroll_store import upsert_student, get_by_uid
#from app.face_capture import capture_one_encoding

_state = {"active": False, "mode": "idle", "course_code": None, "student_id": None, "name": None}
_lock = threading.Lock()

def _status(mqttc, s): 
    publish(mqttc, TOPIC_EVENTS, {"type": "status", "state": s, "ts": int(time.time())})

def start_attendance(mqttc, course_code):
    with _lock:
        _state.update({"active": True, "mode": "attendance", "course_code": course_code})
    msg_scan()
    _status(mqttc, "attendance")

def stop_all(mqttc):
    with _lock:
        _state.update({"active": False, "mode": "idle", "course_code": None, "student_id": None, "name": None})
    msg_closed()
    _status(mqttc, "idle")

def start_enrollment(mqttc, student_id, name):
    with _lock:
        _state.update({"active": True, "mode": "enroll", "student_id": student_id, "name": name})
    msg(["ENROLL MODE", "TAP CARD"])
    publish(mqttc, TOPIC_EVENTS, {"type": "enroll_status", "step": "waiting_rfid", "ts": int(time.time())})

def worker_loop(mqttc):
    msg_idle()
    _status(mqttc, "idle")
    while True:
        time.sleep(0.1)
        with _lock:
            active = _state["active"]
            mode = _state["mode"]
        if not active:
            continue

        if mode == "attendance":
            # RFID first
            msg_scan()
            uid_hex, _ = read_once(timeout_s=30)
            if not uid_hex:
                continue

            sid, rec = get_by_uid(uid_hex)
            name = (rec or {}).get("name", sid)

            if not sid or not rec or not rec.get("encoding"):
                msg_denied()
                publish(mqttc, TOPIC_EVENTS, {
                    "type": "attendance_logged",
                    "student_id": sid or uid_hex,
                    "name": name if sid else None,
                    "rfid_ok": bool(sid),
                    "face_ok": False,
                    "ts": int(time.time())
                })
                time.sleep(1.2)
                msg_scan()
                continue
            ok = True
            msg_face()
            #ok = verify_student_face(sid)
            #if ok:
            msg_granted_name(name)
            publish(mqttc, TOPIC_EVENTS, {
                "type": "attendance_logged",
                "student_id": sid,
                "name": name,
                "rfid_ok": True,
                "face_ok": True,
                "ts": int(time.time())
            })
            time.sleep(1.2)
            msg_scan()

        elif mode == "enroll":
            uid_hex, _ = read_once(timeout_s=60)
            if not uid_hex:
                publish(mqttc, TOPIC_EVENTS, {"type": "enroll_error", "error": "RFID timeout", "ts": int(time.time())})
                msg("RFID TIMEOUT")
                time.sleep(1.5)
                stop_all(mqttc)
                continue

            publish(mqttc, TOPIC_EVENTS, {"type": "enroll_status", "step": "capturing_face", "ts": int(time.time())})
            #msg_face()
            enc = capture_one_encoding(timeout_s=10)
            if not enc:
                publish(mqttc, TOPIC_EVENTS, {"type": "enroll_error", "error": "No face detected", "ts": int(time.time())})
                msg("NO FACE")
                time.sleep(1.5)
                stop_all(mqttc)
                continue

            with _lock:
                sid = _state.get("student_id")
                name = _state.get("name")

            upsert_student(sid, name, uid_hex, enc)

            publish(mqttc, TOPIC_EVENTS, {
                "type": "enroll_complete",
                "student_id": sid,
                "name": name,
                "uid_hex": uid_hex,
                "encoding": enc,
                "ts": int(time.time())
            })

            msg_enrolled_name(name)
            time.sleep(1.5)
            stop_all(mqttc)

def on_message(mqttc, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
    except Exception:
        return
    t = (data.get("type") or "").upper()
    if t == "START":
        start_attendance(mqttc, data.get("course_code", ""))
    elif t == "STOP":
        stop_all(mqttc)
    elif t == "ENROLL_START":
        sid = data.get("student_id", "").strip()
        name = data.get("name", "").strip()
        if sid and name:
            start_enrollment(mqttc, sid, name)

def main():
    mqttc = build_client(on_message_cb=lambda c,u,m: on_message(mqttc=c, userdata=u, msg=m), client_id="edge-pi")
    mqttc.loop_start()
    try:
        worker_loop(mqttc)
    finally:
        mqttc.loop_stop()

if __name__ == "__main__":
    main()
