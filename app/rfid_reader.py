# MFRC522 wiring: SDA/CE0=GPIO8, SCK=11, MOSI=10, MISO=9, RST=25, 3.3V & GND
from mfrc522 import SimpleMFRC522
import RPi.GPIO as GPIO
from time import time, sleep

_reader = SimpleMFRC522()

def read_once(timeout_s=30):
    """
    Blocks until a tag is read or timeout.
    Returns (uid_hex:str, text:str|None) or (None, None) on timeout.
    """
    try:
        GPIO.setwarnings(False)
        t0 = time()
        while time() - t0 < timeout_s:
            try:
                uid, text = _reader.read_no_block()
                if uid:
                    uid_hex = hex(uid)[2:].upper()
                    return uid_hex, (text.strip() if text else None)
            except Exception:
                pass
            sleep(0.1)
        return None, None
    finally:
        GPIO.cleanup()
