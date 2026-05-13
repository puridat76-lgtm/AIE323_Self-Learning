import csv
import cv2
from cvzone.HandTrackingModule import HandDetector
import math
import os
import mediapipe as mp
import subprocess
import platform

def set_brightness(percent):
    """ตั้งค่าความสว่างหน้าจอสำหรับ macOS"""
    brightness_value = percent / 100  # macOS ใช้ค่าระหว่าง 0.0 - 1.0
    system = platform.system()
    
    if system == "Darwin":  # macOS เท่านั้น
        try:
            result = subprocess.run(["which", "brightness"], capture_output=True, text=True)
            if result.stdout.strip():
                subprocess.run(["brightness", str(brightness_value)], check=True)
            else:
                print("⚠️ ไม่พบคำสั่ง brightness กรุณาติดตั้งด้วย 'brew install brightness'")
        except Exception as e:
            print(f"⚠️ ไม่สามารถเปลี่ยนความสว่างได้: {e}")
    else:
        print("⚠️ การตั้งค่าความสว่างรองรับเฉพาะ macOS เท่านั้น")

# สร้างไฟล์ CSV เพื่อบันทึกข้อมูล
with open('hand_detect.csv', mode='w', newline='') as csv_file:
    csv_writer = csv.writer(csv_file)
    headers = [
        'thumb_x', 'thumb_y', 'thumb_z',
        'index_x', 'index_y', 'index_z',
        'distance', 'volume_percent', 'hand_type',
        'brightness_percent'
    ]
    csv_writer.writerow(headers)

# เปิดกล้อง
cap = cv2.VideoCapture(0)
detector = HandDetector(maxHands=2)

# กำหนดค่าระยะที่ใช้ในการปรับระดับเสียงและความสว่าง
min_volume_distance = 20
max_volume_distance = 180
min_brightness_distance = 20
max_brightness_distance = 180

while True:
    success, img = cap.read()
    if not success or img is None:
        print("⚠️ ไม่สามารถอ่านภาพจากกล้องได้")
        continue

    hands, img = detector.findHands(img, flipType=False)
    volume_percent = None
    brightness_percent = None

    if hands:
        for hand in hands:
            thumb_tip = hand["lmList"][4]  # ปลายนิ้วโป้ง
            index_tip = hand["lmList"][8]  # ปลายนิ้วชี้
            distance = math.hypot(thumb_tip[0] - index_tip[0], thumb_tip[1] - index_tip[1])

            if hand["type"] == "Right":
                # ปรับระดับเสียง
                distance = max(min_volume_distance, min(distance, max_volume_distance))
                volume_percent = int((distance - min_volume_distance) / (max_volume_distance - min_volume_distance) * 100)
                os.system(f"osascript -e 'set volume output volume {volume_percent}'")
                cv2.line(img, (thumb_tip[0], thumb_tip[1]), (index_tip[0], index_tip[1]), (0, 255, 0), 3)

            elif hand["type"] == "Left":
                # ปรับความสว่าง
                distance = max(min_brightness_distance, min(distance, max_brightness_distance))
                brightness_percent = int((distance - min_brightness_distance) / (max_brightness_distance - min_brightness_distance) * 100)
                set_brightness(brightness_percent)
                cv2.line(img, (thumb_tip[0], thumb_tip[1]), (index_tip[0], index_tip[1]), (255, 0, 0), 3)

            # บันทึกข้อมูลลง CSV
            row_data = [
                thumb_tip[0], thumb_tip[1], thumb_tip[2],
                index_tip[0], index_tip[1], index_tip[2],
                distance, 
                volume_percent if volume_percent is not None else 0,
                hand["type"],
                brightness_percent if brightness_percent is not None else 0
            ]
            csv_writer.writerow(row_data)

    # แสดงค่า Volume และ Brightness บนหน้าจอ
    if volume_percent is not None:
        cv2.putText(img, f'Volume: {volume_percent}%', (50, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    if brightness_percent is not None:
        cv2.putText(img, f'Brightness: {brightness_percent}%', (50, 100), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

    # แสดงภาพจากกล้อง
    img = cv2.resize(img, (960, 720))
    cv2.imshow("Hand Control - Volume (Right) & Brightness (Left)", img)

    # กด 'q' เพื่อออกจากโปรแกรม
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
