import cv2
import mediapipe as mp
import numpy as np
import pygame

# --- 1. INISIALISASI AUDIO ---
pygame.mixer.init()
try:
    suara_peringatan = pygame.mixer.Sound("suara_ai.mp3")
    suara_aman = pygame.mixer.Sound("suara_aman.mp3")
except:
    suara_peringatan = suara_aman = None

# --- 2. SETTING MEDIAPIPE ---
mp_pose = mp.solutions.pose
# segmentation=True dibutuhkan untuk memisahkan tubuh dari background
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5, enable_segmentation=True)

# --- 3. VARIABEL KONTROL ---
mode_gate = "PEREMPUAN" # Default awal
sudah_bunyi_aman = False

# --- 4. MAIN LOOP ---
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    hasil = pose.process(rgb)

    # --- FILTER KULIT (Deteksi warna kulit) ---
    lower_skin = np.array([0, 48, 80], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)
    mask_kulit = cv2.inRange(hsv, lower_skin, upper_skin)
    
    # Cleaning noise (bintik kecil)
    kernel = np.ones((5, 5), np.uint8)
    mask_kulit = cv2.morphologyEx(mask_kulit, cv2.MORPH_OPEN, kernel)

    if hasil.pose_landmarks and hasil.segmentation_mask is not None:
        lm = hasil.pose_landmarks.landmark
        # Ambil koordinat landmark yang terlihat
        kordinat = {i: (int(lm[i].x * w), int(lm[i].y * h)) for i in range(33) if lm[i].visibility > 0.5}
        
        # Buat mask dari bentuk tubuh (siluet)
        siluet_mask = (hasil.segmentation_mask > 0.5).astype(np.uint8) * 255
        mask_aurat = np.zeros((h, w), dtype=np.uint8)

        # --- LOGIKA DETEKSI AURAT ---
        if mode_gate == "LAKI-LAKI":
            # Aurat laki-laki: Pusar (hip) sampai Lutut (knee)
            if 23 in kordinat and 24 in kordinat:
                y_pusar = int((kordinat[23][1] + kordinat[24][1]) / 2) - 30
                y_lutut = kordinat[25][1] + 30 if 25 in kordinat else h
                cv2.rectangle(mask_aurat, (0, y_pusar), (w, y_lutut), 255, -1)
                mask_aurat = cv2.bitwise_and(mask_aurat, siluet_mask)
        
        else: # PEREMPUAN
            # Aurat perempuan: Seluruh tubuh kecuali wajah dan telapak tangan
            mask_aurat = siluet_mask.copy()
            if 0 in kordinat: # Hapus area wajah dari deteksi pelanggaran
                cv2.circle(mask_aurat, kordinat[0], 85, 0, -1) 
            for i in [15, 16]: # Hapus area telapak tangan
                if i in kordinat: cv2.circle(mask_aurat, kordinat[i], 60, 0, -1)

        # --- CEK PELANGGARAN ---
        # Mencari apakah ada warna kulit di dalam area yang seharusnya tertutup (mask_aurat)
        kulit_di_aurat = cv2.bitwise_and(mask_kulit, mask_aurat)
        pixel_kulit = cv2.countNonZero(kulit_di_aurat)
        total_pixel_tubuh = cv2.countNonZero(mask_aurat)
        persen = (pixel_kulit / total_pixel_tubuh * 100) if total_pixel_tubuh > 0 else 0

        # Threshold toleransi 4.5% (bisa disesuaikan)
        pelanggaran = persen > 4.5 
        warna_ui = (0, 0, 255) if pelanggaran else (0, 255, 0)
        status_txt = "AKSES DITOLAK: AURAT TERLIHAT" if pelanggaran else "AKSES DITERIMA: HIJAB OK"
        
        # Efek visual pada frame
        cv2.putText(frame, f"{status_txt}", (30, 60), cv2.FONT_HERSHEY_DUPLEX, 1.2, warna_ui, 2)
        cv2.putText(frame, f"MODE: {mode_gate}", (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        if pelanggaran:
            # Highlight area yang bocor dengan garis merah
            cnts, _ = cv2.findContours(kulit_di_aurat, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(frame, cnts, -1, (0, 0, 255), 2)
            
            if suara_peringatan and not pygame.mixer.get_busy():
                suara_peringatan.play()
            sudah_bunyi_aman = False
        else:
            if not sudah_bunyi_aman:
                if suara_aman: 
                    pygame.mixer.stop()
                    suara_aman.play()
                sudah_bunyi_aman = True

    # --- UI FOOTER ---
    cv2.putText(frame, "TEKAN 'L' UNTUK PRIA | 'P' UNTUK WANITA | 'Q' KELUAR", (30, h-30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

    cv2.imshow('Smart Mosque Gate - Aurat Detection', frame)
    
    key = cv2.waitKey(1)
    if key == ord('q'): 
        break
    elif key == ord('l'): 
        mode_gate = "LAKI-LAKI"
        sudah_bunyi_aman = False
    elif key == ord('p'): 
        mode_gate = "PEREMPUAN"
        sudah_bunyi_aman = False

cap.release()
cv2.destroyAllWindows()