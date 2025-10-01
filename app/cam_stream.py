from flask import Flask, Response
import cv2

app = Flask(__name__)
cap = cv2.VideoCapture(0)

def gen():
    while True:
        ok, frame = cap.read()
        if not ok:
            continue
        ret, buf = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n")

@app.route("/stream.mjpg")
def stream():
    return Response(gen(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/")
def index():
    return '<img src="/stream.mjpg" style="max-width:100%;">'

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, threaded=True)
