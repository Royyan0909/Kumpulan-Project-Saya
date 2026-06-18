import cv2
import mediapipe as mp
import math

# Fungsi buat ngitung jarak antara 2 titik (Jari vs Bibir)
def hitung_jarak(titik1, titik2):
    return math.hypot(titik2[0] - titik1[0], titik2[1] - titik1[1])

def main():
    # Load AI dari Google MediaPipe buat Tangan dan Wajah
    mp_hands = mp.solutions.hands
    mp_face = mp.solutions.face_mesh
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
    face_mesh = mp_face.FaceMesh(max_num_faces=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)

    # Buka Kamera (Set resolusi HD)
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Bikin Window fleksibel
    cv2.namedWindow('Radar Anti-Rokok', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Radar Anti-Rokok', 1280, 720)

    print("=== SISTEM DETEKSI MEROKOK (GESTURE BASED) ===")
    print("Tekan 'Q' untuk keluar.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        
        # Convert ke RGB buat diproses MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Proses deteksi
        hasil_tangan = hands.process(rgb_frame)
        hasil_wajah = face_mesh.process(rgb_frame)

        bibir_pos = None
        jari_pos = None

        # 1. CARI POSISI BIBIR BAWAH (Titik Landmark no 14 di MediaPipe)
        if hasil_wajah.multi_face_landmarks:
            for face_landmarks in hasil_wajah.multi_face_landmarks:
                titik_bibir = face_landmarks.landmark[14]
                bibir_pos = (int(titik_bibir.x * w), int(titik_bibir.y * h))
                
                # Gambar titik hijau di bibir biar lu bisa lihat
                cv2.circle(frame, bibir_pos, 5, (0, 255, 0), -1)

        # 2. CARI POSISI UJUNG JARI TELUNJUK / TENGAH
        if hasil_tangan.multi_hand_landmarks:
            for hand_landmarks in hasil_tangan.multi_hand_landmarks:
                # Titik no 8 itu ujung telunjuk, 12 ujung jari tengah
                ujung_telunjuk = hand_landmarks.landmark[8] 
                jari_pos = (int(ujung_telunjuk.x * w), int(ujung_telunjuk.y * h))
                
                # Gambar titik biru di jari
                cv2.circle(frame, jari_pos, 8, (255, 0, 0), -1)
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # 3. LOGIKA DETEKSI MEROKOK
        status_text = "AMAN"
        color = (0, 255, 0)

        # Kalau jari sama bibir dua-duanya kedetek di layar
        if bibir_pos and jari_pos:
            jarak = hitung_jarak(bibir_pos, jari_pos)
            
            # Tulis jarak di layar (biar lu gampang nyetel sensitivitasnya)
            cv2.putText(frame, f"Jarak Jari ke Bibir: {int(jarak)}", (30, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            # Kalau jaraknya deket banget (Misal di bawah 60 pixel, tergantung jarak lu ke kamera)
            if jarak < 60:
                status_text = "PERINGATAN: DILARANG MEROKOK!!"
                color = (0, 0, 255)
                # Gambar garis merah nyambungin bibir dan jari (Lock Target)
                cv2.line(frame, bibir_pos, jari_pos, color, 4)
                cv2.putText(frame, "MATIKAN ROKOK LU!", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 2, color, 6)

        # Tulis Status
        cv2.putText(frame, status_text, (50, 90), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

        cv2.imshow('Radar Anti-Rokok', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()