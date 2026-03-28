import cv2
import os
import csv
import time
from datetime import datetime
from collections import deque
from inference import get_model

# ================= CONFIG =================
API_KEY = "ywVaZLSIuGZWUYWIU3mO"  # ใช้ Key เดิมของคุณ
MODEL_ID = "bolt_detection-ye8wb/4"
EXPECTED_COUNT = 6
CONFIDENCE_THRESHOLD = 0.20 # [เพิ่มใหม่] กรองความมั่นใจ 60% ขึ้นไป
SMOOTHING_FRAMES = 10       # [เพิ่มใหม่] เช็คย้อนหลัง 10 เฟรมกันภาพกระพริบ

# ================= INIT =================
model = get_model(model_id=MODEL_ID, api_key=API_KEY)
cap = cv2.VideoCapture(0)

count_history = deque(maxlen=SMOOTHING_FRAMES)
is_currently_defect = False # ตัวแปรเช็คว่าตอนนี้กำลังแจ้งเตือนอยู่ไหม จะได้ไม่เซฟซ้ำ

# สร้างโฟลเดอร์สำหรับเก็บข้อมูล
os.makedirs("dataset", exist_ok=True)       # ของเก่าคุณ
os.makedirs("logs/images", exist_ok=True)   # ของใหม่สำหรับ Auto-Save ของเสีย

CSV_FILE = "logs/defect_log.csv"
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Status", "Detected_Count", "Image_Path"]) # ปรับ Header ให้ดูโปรขึ้น

# ================= LOOP =================
while True:
    start_time = time.time()
    ret, frame = cap.read()
    if not ret:
        break

    results = model.infer(frame)[0]
    predictions = results.predictions
    
    valid_count = 0
    
    # วาด bounding box + confidence เฉพาะตัวที่ผ่านเกณฑ์ Threshold
    for pred in predictions:
        conf = getattr(pred, 'confidence', 0)
        if conf >= CONFIDENCE_THRESHOLD:
            valid_count += 1
            x = int(pred.x - pred.width / 2)
            y = int(pred.y - pred.height / 2)
            w = int(pred.width)
            h = int(pred.height)

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f"{conf:.2f}", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # เก็บประวัติเพื่อความนิ่ง (Smoothing)
    count_history.append(valid_count)

    # ================= SMART LOGIC & LOGGING =================
    # เช็คว่าประวัติเต็ม 10 เฟรมหรือยัง และใน 10 เฟรมนั้นน็อตหายไปตลอดไหม
    if len(count_history) == SMOOTHING_FRAMES and max(count_history) < EXPECTED_COUNT:
        status = "MISSING"
        color = (0, 0, 255) # แดง
        
        # [ทีเด็ด] บันทึกข้อมูลเฉพาะตอนเพิ่งเจอ Defect "ครั้งแรก" เท่านั้น
        if not is_currently_defect:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            img_filename = f"defect_{timestamp}.jpg"
            img_path = os.path.join("logs/images", img_filename)
            
            cv2.imwrite(img_path, frame) # Auto-save รูปของเสีย
            
            with open(CSV_FILE, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([timestamp, status, valid_count, img_path])
                
            print(f"[ALERT] Missing Bolts! Logged to CSV & Saved Image: {img_filename}")
            is_currently_defect = True # ล็อกไว้ จะได้ไม่เซฟรัวๆ จนกว่าน็อตจะครบ

    elif valid_count >= EXPECTED_COUNT:
        status = "OK"
        color = (0, 255, 0) # เขียว
        is_currently_defect = False # รีเซ็ตระบบเมื่อน็อตกลับมาครบ
        
    else:
        status = "ANALYZING..." # สถานะรอยต่อ รอให้ระบบชัวร์
        color = (0, 255, 255) # เหลือง

    # ================= UI & FPS =================
    fps = 1 / (time.time() - start_time) if (time.time() - start_time) > 0 else 0

    cv2.putText(frame, f"Detected bolts: {valid_count}/{EXPECTED_COUNT}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
    cv2.putText(frame, f"Status: {status}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    cv2.putText(frame, f"FPS: {int(fps)}", (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(frame, "Press S = Save Dataset | Q = Quit", (20, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)

    # ================= SHOW =================
    cv2.imshow("Zero Defect AI System", frame)

    key = cv2.waitKey(1) & 0xFF
    
    # กด S เซฟ Dataset แบบเดิมของคุณ
    if key == ord('s'):
        filename = f"dataset/bolt_{int(time.time())}.jpg"
        cv2.imwrite(filename, frame)
        print(f"[INFO] Manually Saved Dataset: {filename}")

    # กด Q ออก
    if key == ord('q'):
        break

# ================= CLEAN =================
cap.release()
cv2.destroyAllWindows()