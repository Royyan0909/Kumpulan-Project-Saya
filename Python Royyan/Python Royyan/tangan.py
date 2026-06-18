import cv2
import mediapipe as mp
import os
import time

# --- INISIALISASI ---
mp_hands = mp.solutions.hands
# max_num_hands=1, tambahkan deteksi 'handedness' (kiri/kanan) secara otomatis
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8) 
mp_draw = mp.solutions.drawing_utils

cap_webcam = cv2.VideoCapture(0)
path_video = 'WhatsApp Video 2026-04-08 at 17.56.59.mp4' 

# --- VARIABEL SCANNER ---
status_sistem = "MENGIMBAS"
waktu_mulai_scan = 0
durasi_target = 3.0 
loading_progress = 0

def cek_telapak_depan(hand_landmarks, handedness_label):
    """
    Fungsi untuk mengecek apakah telapak tangan menghadap kamera.
    Karena kamera di-flip (efek cermin), posisinya kebalik.
    """
    x_jempol = hand_landmarks.landmark[4].x
    x_kelingking = hand_landmarks.landmark[17].x
    
    # Pada kamera cermin (flipped):
    # Jika tangan Kanan (label 'Right'), jempol harusnya di kiri (x lebih kecil) kelingking
    if handedness_label == "Right":
        return x_jempol < x_kelingking
    # Jika tangan Kiri (label 'Left'), jempol harusnya di kanan (x lebih besar) kelingking
    else:
        return x_jempol > x_kelingking

print("=== SISTEM SCANNER TELAPAK DEPAN ===")
print(f"Paskan telapak DEPAN tangan Anda di area kotak selama {durasi_target} detik.")

while True:
    if status_sistem == "MENGIMBAS":
        ret, frame = cap_webcam.read()
        if not ret: break
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hasil = hands.process(rgb_frame)

        # --- GAMBAR PANDUAN PENYELARASAN (ALIGNMENT GUIDE) ---
        # Bikin kotak di tengah layar
        box_x1, box_y1 = int(w/2 - 150), int(h/2 - 200)
        box_x2, box_y2 = int(w/2 + 150), int(h/2 + 150)
        cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), (255, 255, 0), 2)
        cv2.putText(frame, "AREA SCAN", (box_x1 + 100, box_y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        tangan_terdeteksi = False
        orientasi_depan = False
        
        if hasil.multi_hand_landmarks and hasil.multi_handedness:
            # Ambil data landmark dan label Kiri/Kanan
            hand_landmarks = hasil.multi_hand_landmarks[0]
            label_tangan = hasil.multi_handedness[0].classification[0].label
            
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # 1. Cek apakah ada di dalam kotak panduan (cek titik tengah pergelangan)
            pergelangan_x = int(hand_landmarks.landmark[0].x * w)
            pergelangan_y = int(hand_landmarks.landmark[0].y * h)
            
            if box_x1 < pergelangan_x < box_x2 and box_y1 < pergelangan_y < box_y2:
                tangan_terdeteksi = True
                
                # 2. Cek Orientasi Telapak Depan
                orientasi_depan = cek_telapak_depan(hand_landmarks, label_tangan)

        # --- LOGIKA LOADING BAR AMAN ---
        if tangan_terdeteksi:
            if orientasi_depan:
                # Kondisi Aman: Tangan di kotak & Telapak Depan
                if waktu_mulai_scan == 0:
                    waktu_mulai_scan = time.time()
                
                waktu_berjalan = time.time() - waktu_mulai_scan
                loading_progress = min(waktu_berjalan / durasi_target, 1.0)
                
                if waktu_berjalan >= durasi_target:
                    print("[*] Akses Diterima! Memutar video...")
                    cap_webcam.release()
                    if os.path.exists(path_video):
                        cap_video = cv2.VideoCapture(path_video)
                        status_sistem = "MEMUTAR"
                        cv2.destroyAllWindows()
                        continue
                    else:
                        print(f"[-] File video '{path_video}' tidak ada!")
                        break
            else:
                # Kondisi Ditolak: Tangan di kotak, tapi Punggung Tangan
                waktu_mulai_scan = 0
                loading_progress = 0
                cv2.putText(frame, "DITOLAK: HADAPKAN TELAPAK DEPAN!", (w//2-220, h//2), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)
        else:
            waktu_mulai_scan = 0 
            loading_progress = 0

        # --- UI SCANNER BAR ---
        cv2.rectangle(frame, (100, h-80), (w-100, h-40), (50, 50, 50), -1)
        bar_width = int(loading_progress * (w - 200))
        
        if loading_progress > 0:
            cv2.rectangle(frame, (100, h-80), (100 + bar_width, h-40), (0, 255, 0), -1)
            cv2.putText(frame, f"SCANNING... {int(loading_progress*100)}%", (w//2-80, h-90), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "PASKAN TANGAN DI KOTAK", (w//2-130, h-90), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow("Scanner Biometrik Pro", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    elif status_sistem == "MEMUTAR":
        ret, frame_v = cap_video.read()
        if not ret: break
        cv2.imshow("Video Player", frame_v)
        if cv2.waitKey(25) & 0xFF == ord('q'): break

cap_webcam.release()
cv2.destroyAllWindows()