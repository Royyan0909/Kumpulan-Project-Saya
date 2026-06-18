import cv2
import mediapipe as mp

# --- INISIALISASI MEDIAPIPE ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# --- VARIABEL FISIKA RASENGAN ---
status_rasengan = "KOSONG" # Status: KOSONG, DITAHAN, DILEMPAR
bola_x, bola_y = 0, 0
bola_vx, bola_vy = 0, 0 # vx = kecepatan horizontal, vy = kecepatan vertikal
radius = 40 # Gede bolanya

print("=== AR RASENGAN BOUNCING ===")
print("1 Jari (Telunjuk) = TAHAN Rasengan")
print("Buka Telapak Tangan (4 Jari) = LEMPAR Rasengan!")
print("Tekan 'q' untuk keluar.")

while True:
    ret, frame = cap.read()
    if not ret: break

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape # Ambil ukuran layar (tinggi, lebar) buat bates pantulan
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hasil = hands.process(rgb_frame)

    # Default jari (Telunjuk, Tengah, Manis, Kelingking)
    jari_berdiri = [0, 0, 0, 0] 

    if hasil.multi_hand_landmarks:
        for hand_landmarks in hasil.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
            
            # Cek jari mana aja yang berdiri
            ujung_jari = [8, 12, 16, 20]
            for i, id in enumerate(ujung_jari):
                if lm_list[id][2] < lm_list[id - 2][2]: 
                    jari_berdiri[i] = 1
            
            x_tengah = lm_list[9][1]
            y_tengah = lm_list[9][2]

            # --- LOGIKA JUTSU & FISIKA ---
            if jari_berdiri == [1, 0, 0, 0]: 
                # 1. MUNCULIN & TAHAN
                status_rasengan = "DITAHAN"
                bola_x, bola_y = x_tengah, y_tengah - 80
                
                # Set kekuatan lemparan awal (bisa lu ubah-ubah angkanya)
                bola_vx = 30  # Geser ke kanan 30 pixel/frame
                bola_vy = -25 # Melesat ke atas 25 pixel/frame

            elif sum(jari_berdiri) == 4 and status_rasengan == "DITAHAN":
                # 2. LEMPAR (Syarat: Buka tangan pas lagi nahan bola)
                status_rasengan = "DILEMPAR"

    # --- RENDER BOLA & EFEK PANTULAN ---
    # Taruh di luar deteksi tangan, biar bola tetep mantul walau tangan lu ga keliatan kamera!
    
    if status_rasengan == "DITAHAN":
        # Bola nempel di tangan
        cv2.circle(frame, (bola_x, bola_y), radius, (255, 200, 0), -1)
        cv2.circle(frame, (bola_x, bola_y), radius+10, (255, 255, 255), 2)
        cv2.putText(frame, "HOLD!", (bola_x - 30, bola_y + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    elif status_rasengan == "DILEMPAR":
        # 1. Update posisi bola berdasarkan kecepatan
        bola_x += bola_vx
        bola_y += bola_vy

        # 2. Logika Mantul Kanan-Kiri
        if bola_x - radius < 0 or bola_x + radius > w:
            bola_vx *= -1 # Balik arah!

        # 3. Logika Mantul Atas-Bawah
        if bola_y - radius < 0 or bola_y + radius > h:
            bola_vy *= -1 # Balik arah!

        # 4. Gambar bolanya melayang
        cv2.circle(frame, (bola_x, bola_y), radius, (255, 200, 0), -1)
        cv2.circle(frame, (bola_x, bola_y), radius+15, (200, 255, 255), 3)

    cv2.imshow("AR Rasengan Bouncing", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
import mediapipe as mp

# --- INISIALISASI MEDIAPIPE ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# --- VARIABEL FISIKA RASENGAN ---
status_rasengan = "KOSONG" # Status: KOSONG, DITAHAN, DILEMPAR
bola_x, bola_y = 0, 0
bola_vx, bola_vy = 0, 0 # vx = kecepatan horizontal, vy = kecepatan vertikal
radius = 40 # Gede bolanya

print("=== AR RASENGAN BOUNCING ===")
print("1 Jari (Telunjuk) = TAHAN Rasengan")
print("Buka Telapak Tangan (4 Jari) = LEMPAR Rasengan!")
print("Tekan 'q' untuk keluar.")

while True:
    ret, frame = cap.read()
    if not ret: break

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape # Ambil ukuran layar (tinggi, lebar) buat bates pantulan
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hasil = hands.process(rgb_frame)

    # Default jari (Telunjuk, Tengah, Manis, Kelingking)
    jari_berdiri = [0, 0, 0, 0] 

    if hasil.multi_hand_landmarks:
        for hand_landmarks in hasil.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
            
            # Cek jari mana aja yang berdiri
            ujung_jari = [8, 12, 16, 20]
            for i, id in enumerate(ujung_jari):
                if lm_list[id][2] < lm_list[id - 2][2]: 
                    jari_berdiri[i] = 1
            
            x_tengah = lm_list[9][1]
            y_tengah = lm_list[9][2]

            # --- LOGIKA JUTSU & FISIKA ---
            if jari_berdiri == [1, 0, 0, 0]: 
                # 1. MUNCULIN & TAHAN
                status_rasengan = "DITAHAN"
                bola_x, bola_y = x_tengah, y_tengah - 80
                
                # Set kekuatan lemparan awal (bisa lu ubah-ubah angkanya)
                bola_vx = 30  # Geser ke kanan 30 pixel/frame
                bola_vy = -25 # Melesat ke atas 25 pixel/frame

            elif sum(jari_berdiri) == 4 and status_rasengan == "DITAHAN":
                # 2. LEMPAR (Syarat: Buka tangan pas lagi nahan bola)
                status_rasengan = "DILEMPAR"

    # --- RENDER BOLA & EFEK PANTULAN ---
    # Taruh di luar deteksi tangan, biar bola tetep mantul walau tangan lu ga keliatan kamera!
    
    if status_rasengan == "DITAHAN":
        # Bola nempel di tangan
        cv2.circle(frame, (bola_x, bola_y), radius, (255, 200, 0), -1)
        cv2.circle(frame, (bola_x, bola_y), radius+10, (255, 255, 255), 2)
        cv2.putText(frame, "HOLD!", (bola_x - 30, bola_y + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    elif status_rasengan == "DILEMPAR":
        # 1. Update posisi bola berdasarkan kecepatan
        bola_x += bola_vx
        bola_y += bola_vy

        # 2. Logika Mantul Kanan-Kiri
        if bola_x - radius < 0 or bola_x + radius > w:
            bola_vx *= -1 # Balik arah!

        # 3. Logika Mantul Atas-Bawah
        if bola_y - radius < 0 or bola_y + radius > h:
            bola_vy *= -1 # Balik arah!

        # 4. Gambar bolanya melayang
        cv2.circle(frame, (bola_x, bola_y), radius, (255, 200, 0), -1)
        cv2.circle(frame, (bola_x, bola_y), radius+15, (200, 255, 255), 3)

    cv2.imshow("AR Rasengan Bouncing", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()