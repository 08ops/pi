import json, os
from .config import STUDENTS_JSON

def load_store():
    if not os.path.exists(STUDENTS_JSON):
        return {}
    try:
        with open(STUDENTS_JSON, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def save_store(data):
    os.makedirs(os.path.dirname(STUDENTS_JSON), exist_ok=True)
    with open(STUDENTS_JSON, "w") as f:
        json.dump(data, f)

def upsert_student(student_id, name, uid_hex, encoding):
    db = load_store()
    db[student_id] = {"name": name, "uid_hex": uid_hex, "encoding": encoding}
    save_store(db)

def get_by_uid(uid_hex):
    db = load_store()
    for sid, rec in db.items():
        if rec.get("uid_hex") == uid_hex:
            return sid, rec
    return None, None

def get_encoding(student_id):
    db = load_store()
    rec = db.get(student_id)
    return (rec or {}).get("encoding")
