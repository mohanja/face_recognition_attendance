import cv2
import face_recognition
import os
import time
from attendance_xlsx import mark_in, mark_out, mark_unknown
from arduino_module import send_serial

# All global variables here (copy from your code)
status = {}
last_signal_time = {}
unknown_global_lock = {"IN": False, "OUT": False}
unknown_face_active = {"IN": False, "OUT": False}
last_unknown_time = {"IN": 0, "OUT": 0}

DIRECTION_DELAY = 8
UNKNOWN_COOLDOWN = 15
ACTION_DELAY = 5

def load_known_faces(path):
    images = []
    names = []

    for file in os.listdir(path):
        img = cv2.imread(f'{path}/{file}')
        if img is not None:
            images.append(img)
            names.append(os.path.splitext(file)[0])

    encodings = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_encodings(img)
        if faces:
            encodings.append(faces[0])

    return encodings, names

def process_frame(frame, mode, known_encodings, names):
    global last_unknown_time

    small = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb)
    encodes = face_recognition.face_encodings(rgb, faces)

    now = time.time()

    for encode_face, face_loc in zip(encodes, faces):
        distances = face_recognition.face_distance(known_encodings, encode_face)

        if len(distances) == 0:
            continue

        match_index = distances.argmin()
        min_distance = distances[match_index]

        if min_distance < 0.50:
            name = names[match_index].upper()

            if mode == "IN":
                if status.get(name) != "IN":
                    if now - last_signal_time.get(name, 0) > DIRECTION_DELAY:
                        print("IN:", name)
                        mark_in(name)
                        status[name] = "IN"
                        send_serial('G')
                        last_signal_time[name] = now

            elif mode == "OUT":
                if status.get(name) == "IN":
                    print("OUT:", name)
                    mark_out(name)
                    status[name] = "OUT"
                    send_serial('R')

        else:
            if unknown_face_active[mode]:
                break

            if now - last_unknown_time[mode] < UNKNOWN_COOLDOWN:
                break

            unknown_face_active[mode] = True
            last_unknown_time[mode] = now

            print(f"⚠️ UNAUTHORIZED PERSON DETECTED({mode})")
            mark_unknown(mode)
            send_serial('Y')
            break

    return frame