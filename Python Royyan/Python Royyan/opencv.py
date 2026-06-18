import cv2
import mediapipe as mp
import numpy as np

# Inisialisasi MediaPipe untuk mendeteksi tangan
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Buka Webcam
cap = cv2.VideoCapture(0)
cap.set(3, 1280) # Lebar kamera
cap.set(4, 720)  # Tinggi kamera

# Siapkan kanvas kosong untuk menggambar
canvas = None

# Variabel untuk menyimpan posisi jari sebelumnya
xp, yp = 0, 0

print("Kamera aktif! Aturan main:")
print("- Angkat HANYA Jari Telunjuk untuk MENGGAMBAR.")
print("- Angkat Jari Telunjuk + Jari Tengah untuk BERPINDAH (Pause menggambar).")
print("- Tekan tombol 'c' di keyboard untuk HAPUS layar.")
print("- Tekan tombol 'q' di keyboard untuk KELUAR.")

while True:
    # Baca frame dari kamera
    success, frame = cap.read()
    if not success:
        break
    
    # Flip frame supaya seperti cermin (biar gak bingung arah geraknya)
    frame = cv2.flip(frame, 1)
    
    # Buat kanvas hitam dengan ukuran yang sama persis dengan frame kamera (hanya sekali di awal)
    if canvas is None:
        canvas = np.zeros_like(frame)

    # MediaPipe butuh format RGB, sedangkan OpenCV defaultnya BGR
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Proses deteksi tangan
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Ambil semua titik koordinat tangan
            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
            
            # Pastikan titik tangan terdeteksi
            if len(lm_list) != 0:
                # Koordinat Ujung Jari Telunjuk (titik 8)
                x1, y1 = lm_list[8][1:]
                # Koordinat Ujung Jari Tengah (titik 12)
                x2, y2 = lm_list[12][1:]

                # Cek jari mana yang sedang berdiri
                # Kalau posisi Y ujung jari lebih kecil dari ruas bawahnya, berarti jari berdiri
                fingers = []
                # Jari Telunjuk
                if lm_list[8][2] < lm_list[6][2]: fingers.append(1)
                else: fingers.append(0)
                # Jari Tengah
                if lm_list[12][2] < lm_list[10][2]: fingers.append(1)
                else: fingers.append(0)

                # MODE 1: PINDAH / SELEKSI (Telunjuk & Tengah Berdiri) -> JANGAN MENGGAMBAR
                if fingers[0] == 1 and fingers[1] == 1:
                    xp, yp = 0, 0 # Reset posisi biar gak narik garis dari posisi lama
                    cv2.rectangle(frame, (x1, y1 - 15), (x2, y2 + 15), (0, 0, 255), cv2.FILLED)
                    cv2.putText(frame, "Mode Pindah", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

                # MODE 2: MENGGAMBAR (Hanya Telunjuk Berdiri) -> GAMBAR GARIS
                if fingers[0] == 1 and fingers[1] == 0:
                    cv2.circle(frame, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                    cv2.putText(frame, "Mode Menggambar", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 3)
                    
                    if xp == 0 and yp == 0:
                        xp, yp = x1, y1
                    
                    # Gambar garis di KANVAS (Warna biru: BGR -> 255, 0, 0), ketebalan 10
                    cv2.line(canvas, (xp, yp), (x1, y1), (255, 0, 0), 10)
                    xp, yp = x1, y1
            
            # Gambar titik-titik tangan di layar kamera (opsional, biar keren)
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
    
    else:
        # Kalau tangan gak terdeteksi, reset posisi x dan y
        xp, yp = 0, 0

    # Menggabungkan kanvas gambar dengan frame kamera
    # 1. Ubah kanvas jadi grayscale
    img_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    # 2. Threshold untuk jadikan mask (hitam putih)
    _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
    
    # --- BAGIAN YANG ERROR SUDAH DIPERBAIKI DI BAWAH INI ---
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR) 
    # -------------------------------------------------------
    
    # 3. Tempelkan mask ke frame, lalu timpa dengan warna dari kanvas
    frame = cv2.bitwise_and(frame, img_inv)
    frame = cv2.bitwise_or(frame, canvas)

    # Tampilkan ke layar
    cv2.imshow("Kamera Layar Sentuh Bro", frame)

    # Logika Keyboard
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'): # Tekan 'q' untuk quit
        break
    elif key == ord('c'): # Tekan 'c' untuk clear/hapus layar
        canvas = np.zeros_like(frame)

# Bersihkan dan tutup kamera
cap.release()
cv2.destroyAllWindows()