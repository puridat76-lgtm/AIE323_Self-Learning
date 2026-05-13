import csv
import cv2
from cvzone.HandTrackingModule import HandDetector
import math
import os
import mediapipe as mp 
 

# 
with open('hand_detect.csv', mode='w', newline='') as csv_file:
    csv_writer = csv.writer(csv_file)
    # 
    headers = [
        'thumb_x', 'thumb_y', 'thumb_z', # 
        'index_x', 'index_y', 'index_z', # 
        'distance', 'volume_percent', 'hand_type' # 
    ]
    csv_writer.writerow(headers) #
 
    # 
    cap = cv2.VideoCapture(0) # 
    detector = HandDetector() # 
 
    #
    min_distance = 20 # 
    max_distance = 180 # 
 
    while True: #
        success, img = cap.read()
        if not success or img is None:
            print("⚠️ ไม่สามารถอ่านภาพจากกล้องได้") # 
            continue # 
        #
        hands, img = detector.findHands(img, flipType=False) # 
 
        if hands:
            hand = hands[0]  # 
            if hand["type"] == "Right": # 
                thumb_tip = hand["lmList"][4]  # 
                index_tip = hand["lmList"][8]  # 
 
                # 
                distance = math.hypot(thumb_tip[0] - index_tip[0], thumb_tip[1] - index_tip[1]) 
              
                distance = max(min_distance, min(distance, max_distance))
               
                # 🔹 แปลงระยะห่างเป็นเปอร์เซ็นต์ของระดับเสียง
                volume_percent = int((distance - min_distance) / (max_distance - min_distance) * 100)
                '''ใช้ Normalization Formula'''
                # 🔹 บันทึกข้อมูลลงไฟล์ CSV
                row_data = [
                    thumb_tip[0], thumb_tip[1], thumb_tip[2],  # พิกัดของนิ้วโป้ง
                    index_tip[0], index_tip[1], index_tip[2],  # พิกัดของนิ้วชี้
                    distance, volume_percent, hand["type"] # ระยะห่าง, ระดับเสียง, ประเภทของมือ
                ]
                csv_writer.writerow(row_data) # เขียนข้อมูลลงไฟล์ CSV
 
                # 🔹 ปรับระดับเสียงของระบบ
                os.system(f"osascript -e 'set volume output volume {volume_percent}'")
                '''
                ฟังก์ชั่น os.syste/m() ในที่นี้ให้ใช้รันคำสั่ง AppleScript ผ่าน osascript 
                เพื่อควบคุมการควบคุมของ macOS

                osascript -e 'ตั้งค่าระดับเสียงเอาต์พุต {volume_percent}'
                osascript -e เป็นคำสั่งที่ใช้รัน AppleScript บน macOS
                '''
                # 🔹 วาดเส้นเชื่อมระหว่างนิ้วโป้งและนิ้วชี้
                cv2.line(img, (thumb_tip[0], thumb_tip[1]), (index_tip[0], index_tip[1]), (0, 255, 0), 3)
                '''cv2.line(ภาพ, จุดเริ่มต้น, จุดสิ้นสุด, สี, ความหนาของเส้น)'''

                # 🔹 แสดงเปอร์เซ็นต์ระดับเสียงบนหน้าจอ
                cv2.putText(img, f'Volume: {volume_percent}%', (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                '''
                cv2.putText(ภาพ, ข้อความ, ตำแหน่ง, แบบอักษร, ขนาดตัวอักษร, สี, ความหนาของเส้น)
                '''

        # 🔹 ปรับขนาดหน้าต่างแสดงผล
        img = cv2.resize(img, (960, 720)) 
        cv2.imshow("Image", img) # แสดงภาพจากกล้อง

        # 🔹 กด 'q' เพื่อออกจากโปรแกรม
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # 🔹 ปิดกล้องและหน้าต่างแสดงผลเมื่อจบโปรแกรม
    cap.release()
    cv2.destroyAllWindows()