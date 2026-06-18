import cv2
import numpy as np

def main():
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    cap = cv2.VideoCapture(0)
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cv2.namedWindow('Radar Keamanan', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Radar Keamanan', 1280, 720)

    print("=== SISTEM DETEKSI PENYUSUP (ANTI-ILANG) ===")
    
    # ==========================================
    # VARIABEL MEMORI BUAT NGINCAR TARGET
    # ==========================================
    last_torso = None   # Nyimpen posisi badan terakhir
    missing_frames = 0  # Ngitung berapa lama wajah lu hilang
    MAX_MISSING = 15    # Toleransi wajah hilang (15 frame / sekitar setengah detik)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Ubah scaleFactor jadi 1.2 dan minNeighbors 4 biar lebih sensitif nangkap wajah
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=4)

        if len(faces) > 0:
            # Ambil wajah paling gede (kalau ada banyak orang, dia fokus ke lu yang paling dekat)
            (x, y, w, h) = max(faces, key=lambda rect: rect[2]*rect[3])
            
            # Hitung posisi badan
            torso_y = y + h
            torso_h = int(h * 2.5) 
            torso_x = max(0, x - int(w * 0.5))
            torso_w = int(w * 2)

            # Pastikan nggak keluar batas layar
            if torso_y + torso_h > frame.shape[0]: torso_h = frame.shape[0] - torso_y
            if torso_x + torso_w > frame.shape[1]: torso_w = frame.shape[1] - torso_x

            # Simpan ke memori & reset hitungan frame hilang
            if torso_h > 0 and torso_w > 0:
                last_torso = (torso_x, torso_y, torso_w, torso_h)
                missing_frames = 0
        else:
            # Kalau wajah hilang, hitung miss-nya
            missing_frames += 1
            # Kalau hilangnya kelamaan (lebih dari 15 frame), baru target dilepas
            if missing_frames > MAX_MISSING:
                last_torso = None

        # ==========================================
        # JALANKAN DETEKSI KULIT (Pakai data memori)
        # ==========================================
        if last_torso is not None:
            (tx, ty, tw, th) = last_torso
            torso_hsv = hsv_frame[ty:ty+th, tx:tx+tw]

            lower_skin = np.array([0, 20, 70], dtype=np.uint8)
            upper_skin = np.array([20, 255, 255], dtype=np.uint8)
            skin_mask = cv2.inRange(torso_hsv, lower_skin, upper_skin)
            
            skin_pixels = cv2.countNonZero(skin_mask)
            total_pixels = tw * th
            skin_percent = (skin_pixels / total_pixels) * 100

            if skin_percent > 40.0:
                color = (0, 0, 255)
                text = "TARGET LOCKED: PENYUSUP!!"
                cv2.putText(frame, "WOI PAKAI BAJU LU!", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 2, color, 5)
            else:
                color = (0, 255, 0)
                text = "AMAN (Baju Terdeteksi)"

            cv2.rectangle(frame, (tx, ty), (tx+tw, ty+th), color, 3)
            cv2.putText(frame, text, (tx, ty - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.putText(frame, f"Kulit: {skin_percent:.1f}%", (tx, ty + th + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        cv2.imshow('Radar Keamanan', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()