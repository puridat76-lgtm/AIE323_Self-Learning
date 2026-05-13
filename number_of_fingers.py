import cv2
from cvzone.HandTrackingModule import HandDetector

cap = cv2.VideoCapture(0) # เชื่อมต่อกับกล้อง MacBook
detector = HandDetector() # สร้าง Odject Detetion ตรวจจับมือ
while True:
    ret, frame = cap.read() # อ่านภาพจากกล้อง ผลลัพธ์ที่ได้คือ ret คือ อ่านภาพได้สำเร็จหรือไม่, frame ภาพที่อ่านได้จากล้อง
    if ret:  
        frame = cv2.resize(frame, (960, 720)) 
        hands, frame = detector.findHands(frame) # ตรวจจับมือ
        print(hands)
        if hands: # เมื่อตรวจพบมือ
            for hand in hands: # หามือขวา
                if hand["type"] == "Left" : # กำหนดเฉพาะมือขวาสำหรับการคำนวณเท่านั้น
                    fingers = detector.fingersUp(hand) # นับจำนวณนิ้วมือทั้งหมดในมือ
                    fingerCount = fingers.count(1) # 1 = นับจำนวณนิ้วที่ยกขึ้น 0 = นับจำนวณนิ้งที่ไม่ได้ยก
                    cv2.putText(frame, f'Fingers: {fingerCount}' , (10,100),cv2.FONT_HERSHEY_SIMPLEX, 1.5,(0, 0, 255),3)
        cv2.imshow("Frame", frame)
        '''cv2.putText(ภาพ, ข้อความ, ตำแหน่ง, แบบอักษร, ขนาดตัวอักษร, สี, ความหนาของเส้น)'''
    if cv2.waitKey(1) == ord("q"):
        break # ออกจากลูปโดยการกดปุม  q
cap.release() # เปิดกล้อง
cv2.destroyAllWindows() # ปิดหน้าต่างทั้งหมด





