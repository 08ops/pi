from luma.core.interface.serial import i2c
from luma.oled.device import sh1106
from PIL import Image, ImageDraw, ImageFont
from .config import OLED_I2C_ADDR

serial = i2c(port=1, address=OLED_I2C_ADDR)
device = sh1106(serial)

def _draw(lines, y0=6):
    img = Image.new("1", (device.width, device.height))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
    except:
        font = None
    y = y0
    for line in lines:
        d.text((6, y), str(line), fill=255, font=font)
        y += 12
    device.display(img)

def msg_idle():           _draw(["READY", "Press START"])
def msg_scan():           _draw(["SCAN RFID..."])
def msg_face():           _draw(["LOOK AT CAMERA..."])
def msg_granted(sid):     _draw(["ACCESS GRANTED", f"ID: {str(sid)[:18]}"])
def msg_denied():         _draw(["ACCESS DENIED"])
def msg_closed():         _draw(["SESSION CLOSED"])
def msg_enrolled_name(n): _draw(["ENROLL OK", str(n)[:18]])
def msg_granted_name(n):  _draw(["ACCESS GRANTED", str(n)[:18]])
def msg(text):            _draw([text])
