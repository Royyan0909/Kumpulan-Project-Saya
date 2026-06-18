import cv2
import mediapipe as mp
import os
import time

# --- INISIALISASI ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8) 
mp_draw = mp.solutions.drawing_utils

cap_webcam = cv2.VideoCapture(0)
path_video = 'WhatsApp Video 2026-04-08 at 17.56.59.mp4' 

# --- VARIABEL SCANNER ---
waktu_mulai_scan = 0
durasi_target = 3.0 # Tahan 3 detik
loading_progress = 0

def cek_telapak_depan(hand_landmarks, handedness_label):
    """Cek apakah yang di-scan adalah telapak bagian depan"""
    x_jempol = hand_landmarks.landmark[4].x
    x_kelingking = hand_landmarks.landmark[17].x
    
    if handedness_label == "Right":
        return x_jempol < x_kelingking
    else:
        return x_jempol > x_kelingking

print("=== SISTEM SCANNER PRO DENGAN AUTO-PLAY AUDIO ===")
print(f"Paskan telapak DEPAN tangan Anda di area kotak selama {durasi_target} detik.")

while True:
    ret, frame = cap_webcam.read()
    if not ret: break
    
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hasil = hands.process(rgb_frame)

    # --- GAMBAR PANDUAN PENYELARASAN (ALIGNMENT GUIDE) ---
    box_x1, box_y1 = int(w/2 - 150), int(h/2 - 200)
    box_x2, box_y2 = int(w/2 + 150), int(h/2 + 150)
    cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), (255, 255, 0), 2)
    cv2.putText(frame, "AREA SCAN", (box_x1 + 100, box_y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    tangan_terdeteksi = False
    orientasi_depan = False
    
    if hasil.multi_hand_landmarks and hasil.multi_handedness:
        hand_landmarks = hasil.multi_hand_landmarks[0]
        label_tangan = hasil.multi_handedness[0].classification[0].label
        
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        pergelangan_x = int(hand_landmarks.landmark[0].x * w)
        pergelangan_y = int(hand_landmarks.landmark[0].y * h)
        
        if box_x1 < pergelangan_x < box_x2 and box_y1 < pergelangan_y < box_y2:
            tangan_terdeteksi = True
            orientasi_depan = cek_telapak_depan(hand_landmarks, label_tangan)

    # --- LOGIKA LOADING BAR & BUKA VIDEO ---
    if tangan_terdeteksi:
        if orientasi_depan:
            if waktu_mulai_scan == 0:
                waktu_mulai_scan = time.time()
            
            waktu_berjalan = time.time() - waktu_mulai_scan
            loading_progress = min(waktu_berjalan / durasi_target, 1.0)
            
            # JIKA BAR PENUH 100%
            if waktu_berjalan >= durasi_target:
                print("\n[*] Akses Diterima! Membuka video dengan Media Player...")
                
                # 1. Matikan kamera dan tutup jendela
                cap_webcam.release()
                cv2.destroyAllWindows()
                
                # 2. Eksekusi "Jalan Ninja": Buka pakai sistem Windows langsung
                if os.path.exists(path_video):
                    os.startfile(path_video)
                else:
                    print(f"[-] ERROR: File video '{path_video}' tidak ditemukan di folder ini!")
                
                # 3. Hentikan program Python
                break 
        else:
            # Ditolak karena pake punggung tangan
            waktu_mulai_scan = 0
            loading_progress = 0
            cv2.putText(frame, "DITOLAK: HADAPKAN TELAPAK DEPAN!", (w//2-240, h//2), 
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

    cv2.imshow("Scanner Biometrik Pro + Audio", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

# Buat jaga-jaga kalau tombol 'q' ditekan sebelum selesai scan
if cap_webcam.isOpened():
    cap_webcam.release()
cv2.destroyAllWindows()