import cv2
import os
import time

# สร้างโฟลเดอร์ dataset รอไว้เลยถ้ายังไม่มี
os.makedirs("dataset", exist_ok=True)

cap = cv2.VideoCapture(0)

print("="*40)
print("📸 DATA COLLECTION MODE")
print(" กดปุ่ม 'S' : เพื่อถ่ายรูป (เซฟลงโฟลเดอร์ dataset)")
print(" กดปุ่ม 'Q' : เพื่อปิดโปรแกรม")
print("="*40)

photo_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: ไม่สามารถเปิดกล้องได้")
        break

    # ใส่ข้อความแนะนำบนหน้าจอ (ข้อความนี้จะไม่ถูกเซฟลงไปในรูปจริงครับ)
    display_frame = frame.copy()
    cv2.putText(display_frame, f"Saved: {photo_count} photos", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(display_frame, "Press 'S' to Save | 'Q' to Quit", (20, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Data Collector - Clean Images", display_frame)

    key = cv2.waitKey(1) & 0xFF

    # ถ้ากดปุ่ม 's' หรือ 'S' บนคีย์บอร์ด
    if key == ord('s') or key == ord('S'):
        # เซฟ frame ต้นฉบับ (ที่ไม่มีตัวหนังสือ)
        filename = f"dataset/bolt_{int(time.time())}.jpg"
        cv2.imwrite(filename, frame)
        photo_count += 1
        print(f"[OK] 📸 ถ่ายรูปสำเร็จ! เซฟไฟล์: {filename}")
        
        # ทำเอฟเฟกต์หน้าจอกระพริบขาว 1 แวบ ให้รู้ว่ากดติดแล้ว
        flash = cv2.bitwise_not(display_frame)
        cv2.imshow("Data Collector - Clean Images", flash)
        cv2.waitKey(50) 

    # ถ้ากดปุ่ม 'q' หรือ 'Q' ให้ออก
    elif key == ord('q') or key == ord('Q'):
        break

cap.release()
cv2.destroyAllWindows()