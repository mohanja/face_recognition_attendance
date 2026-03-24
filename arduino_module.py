import serial
import time

arduino = serial.Serial('COM6', 9600)
time.sleep(2)

signal_queue = []
last_arduino_time = 0
ARDUINO_DELAY = 5

def send_serial(signal):
    try:
        print("Sending:", signal)
        arduino.write(signal.encode())
        time.sleep(3)
    except Exception as e:
        print("Error:", e)

def process_arduino_queue():
    global last_arduino_time

    now = time.time()

    if not signal_queue:
        return

    if now - last_arduino_time < ARDUINO_DELAY:
        return

    signal = signal_queue.pop(0)

    try:
        arduino.write((signal + '\n').encode())
        last_arduino_time = now
    except Exception as e:
        print("Serial Error:", e)