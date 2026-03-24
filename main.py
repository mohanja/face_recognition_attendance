import cv2
import time
import schedule
from face_module import process_frame, load_known_faces
from arduino_module import send_serial, process_arduino_queue
from attendance_xlsx import send_email

# Load faces
known_encodings, names = load_known_faces("dataset")

# Schedule email
schedule.every(4).minutes.do(send_email)

# Cameras
cap_in = cv2.VideoCapture(0)
cap_out = cv2.VideoCapture("http://192.0.0.4:8080/video", cv2.CAP_FFMPEG)
cap_out.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("System Started (24/7)...")

while True:
    try:
        schedule.run_pending()

        ret1, frame_in = cap_in.read()
        ret2, frame_out = cap_out.read()

        process_arduino_queue()

        if not ret1:
            continue

        if not ret2 or frame_out is None:
            cap_out.release()
            time.sleep(1)
            cap_out = cv2.VideoCapture("http://192.0.0.4:8080/video", cv2.CAP_FFMPEG)
            continue

        frame_in = process_frame(frame_in, "IN", known_encodings, names)
        frame_out = process_frame(frame_out, "OUT", known_encodings, names)

        cv2.imshow("IN Camera", frame_in)
        cv2.imshow("OUT Camera", frame_out)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.02)

    except Exception as e:
        print("ERROR:", e)

cap_in.release()
cap_out.release()
cv2.destroyAllWindows()