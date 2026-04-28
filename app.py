import cv2
import sqlite3
import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from flask import Flask, render_template, Response, jsonify
from ultralytics import YOLO

app = Flask(__name__)
model = YOLO('yolov8n.pt')
alert_active = False

def init_db():
    conn = sqlite3.connect('surveillance.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS detections 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       time TEXT, object TEXT)''')
    conn.commit()
    conn.close()

def log_to_db(label):
    conn = sqlite3.connect('surveillance.db')
    cursor = conn.cursor()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO detections (time, object) VALUES (?, ?)", (now, label))
    conn.commit()
    conn.close()

def send_email_alert(frame):
    try:
        sender = "your_email@gmail.com"
        receiver = "receiver_email@gmail.com"
        app_password = "your_app_password_here"

        msg = MIMEMultipart()
        msg['Subject'] = "🚨 INTRUDER DETECTED!"
        msg['From'] = sender
        msg['To'] = receiver

        body = MIMEText("Person detected by AI Surveillance System!")
        msg.attach(body)

        ret, buffer = cv2.imencode('.jpg', frame)
        msg.attach(MIMEImage(buffer.tobytes(), name="detected.jpg"))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(msg)
            print("✅ Email alert sent!")
    except Exception as e:
        print(f"❌ Email error: {e}")

def generate_frames():
    global alert_active
    
    cap = None
    for i in range(3):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            print(f"✅ Camera found at index {i}")
            break
    
    if not cap or not cap.isOpened():
        print("❌ No camera found!")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    last_email_time = datetime.datetime.min
    
    while True:
        success, frame = cap.read()
        if not success:
            print("❌ Failed to read frame")
            break
        
        results = model(frame, stream=True, conf=0.5)
        
        for r in results:
            for box in r.boxes:
                if int(box.cls[0]) == 0:
                    alert_active = True
                    log_to_db("Person")
                    
                    current_time = datetime.datetime.now()
                    if (current_time - last_email_time).seconds > 30:
                        send_email_alert(frame)
                        last_email_time = current_time
                    
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, "PERSON", (x1, y1-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/check_alert')
def check_alert():
    global alert_active
    status = alert_active
    alert_active = False
    return jsonify({"alert": status})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)