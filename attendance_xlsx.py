from openpyxl import Workbook, load_workbook
from datetime import datetime
import os
import threading
import smtplib
from email.message import EmailMessage
import schedule

file_lock = threading.Lock()
file = "attendance.xlsx"

# ✅ Create file if not exists
def create_file():
    if not os.path.exists(file):
        wb = Workbook()
        ws = wb.active
        ws.append(["Name", "Date", "IN Time", "OUT Time"])
        wb.save(file)

# ✅ MARK IN
def mark_in(name):
  with file_lock:
    create_file()

    wb = load_workbook(file)
    ws = wb.active

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # Check if already IN today without OUT
    for row in ws.iter_rows(min_row=2):
        if row[0].value == name and row[1].value == date and row[3].value is None:
            wb.save(file)
            return

    # Add new row
    ws.append([name, date, time, None])
    wb.save(file)

    print(f"IN Saved: {name} at {time}")

# ✅ MARK OUT
def mark_out(name):
  with file_lock:
    create_file()

    wb = load_workbook(file)
    ws = wb.active

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # Find latest IN without OUT
    for row in reversed(list(ws.iter_rows(min_row=2))):
        if row[0].value == name and row[1].value == date and row[3].value is None:
            row[3].value = time
            wb.save(file)
            print(f"OUT Saved: {name} at {time}")
            return

    # If no IN found, still log
    ws.append([name, date, None, time])
    wb.save(file)

# ✅ UNKNOWN PERSON
def mark_unknown(mode):
   with file_lock: 
    try: 
        create_file()
        wb = load_workbook(file)
        ws = wb.active

        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

    # ===== UNKNOWN IN =====
        if mode == "IN":
          # check if already open entry exists
          for row in reversed(list(ws.iter_rows(min_row=2))):
            if row[0].value == "UNKNOWN" and row[1].value == date and row[3].value is None:
                return  # already active

          ws.append(["UNKNOWN", date, time, None])
          print("UNKNOWN IN saved")

    # ===== UNKNOWN OUT =====
        elif mode == "OUT":
          for row in reversed(list(ws.iter_rows(min_row=2))):
            if row[0].value == "UNKNOWN" and row[1].value == date and row[3].value is None:
                row[3].value = time
                print("UNKNOWN OUT saved")
                break

        wb.save(file)
        wb.close()
    except PermissionError:
       print("⚠️ Excel file is open! Close it and try again.")

def send_email():
    try:
        msg = EmailMessage()
        msg['Subject'] = 'Attendance Report'
        msg['From'] = 'mohanja555@gmail.com'
        msg['To'] = '20211843mohan@gmail.com'

        msg.set_content('Attached is the latest attendance report.')

        with open('attendance.xlsx', 'rb') as f:
            file_data = f.read()

        msg.add_attachment(file_data, maintype='application',
                           subtype='octet-stream', filename='attendance.xlsx')

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login('mohanja555@gmail.com', 'dduo mrhc cfue lniw')
        server.send_message(msg)
        server.quit()

        print("📧 Email sent successfully")

    except Exception as e:
        print("Email Error:", e)



    