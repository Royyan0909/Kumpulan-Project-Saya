import cv2
import numpy as np

def main():
    # Load model AI generik (pakai Haar Cascade default buat deteksi benda generik)
    # *Catatan: Untuk deteksi aurat/orang sholat kita pake MediaPipe/YOLO.*
    # *Untuk deteksi barang mencurigakan ini, kita pake contoh Haar Cascade deteksi benda generik.*
    # *Lu bisa ganti file .xml nya dengan model YOLO/SSD/Faster R-CNN yang dilatih spesifik.*
    body_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml') 
    
    # Buka Kamera (Set resolusi HD)
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Bikin Window fleksibel
    cv2.namedWindow('Radar Anti-Narkotika (Simulasi)', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Radar Anti-Narkotika (Simulasi)', 1280, 720)

    print("=== SISTEM DETEKSI BARANG MENCURIGAKAN (SIMULASI) ===")
    print("Tekan 'Q' untuk keluar.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1) # Flip biar kaya cermin
        h, w, _ = frame.shape
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # 1. DETEKSI BENTUK GENERIK (Kita coba deteksi orang dulu sebagai contoh objek)
        # *Untuk barang mencurigakan spesifik, ini harus diganti model AI yang sesuai.*
        benda_mencurigakan = body_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))

        # 2. DETEKSI TEKSTUR & WARNA (Simulasi bubuk putih mencurigakan generik)
        # Rentang warna HSV untuk "putih" generik mencurigakan (misal tawas, garem kotor, bubuk generik)
        # *Ini generik ya, bisa disesuaikan kalau mau target warna spesifik.*
        lower_white = np.array([0, 0, 168], dtype=np.uint8) 
        upper_white = np.array([172, 111, 255], dtype=np.uint8)
        mask_white = cv2.inRange(hsv_frame, lower_white, upper_white)

        status_teks = "AMAN"
        warna_status = (0, 255, 0) # HIJAU default
        alarm_on = False

        # Tampilkan mask warna putih (Debugging: biar lu bisa liat apa yang AI anggep putih)
        # cv2.imshow('Mask Putih Mencurigakan', mask_white)

        # 3. LOGIKA DETEKSI & ALARM
        # *Contoh: Kalau deteksi 'orang' (sebagai objek generik) DAN di deketnya ada banyak warna putih generik mencurigakan.*
        for (bx, by, bw, bh) in benda_mencurigakan:
            # Ambil area di sekitar objek yang dideteksi
            benda_roi_hsv = hsv_frame[by:by+bh, bx:bx+bw]
            benda_roi_white_mask = mask_white[by:by+bh, bx:bx+bw]
            
            # Hitung seberapa banyak pixel putih generik mencurigakan di dalam area objek
            total_pixel_roi = bw * bh
            pixel_putih = cv2.countNonZero(benda_roi_white_mask)
            persen_putih = (pixel_putih / total_pixel_roi) * 100

            # *Kalau lebih dari 5% area objek adalah warna putih generik mencurigakan.*
            if persen_putih > 5.0: 
                alarm_on = True
                warna_status = (0, 0, 255) # MERAH
                status_teks = "PERINGATAN: BARANG MENCURIGAKAN!!"
                
                # Gambar kotak merah di barang mencurigakan
                cv2.rectangle(frame, (bx, by), (bx+bw, by+bh), warna_status, 3)
                cv2.putText(frame, f"Bubuk Putih: {persen_putih:.1f}%", (bx, by + bh + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, warna_status, 2)
                
                # Tampilkan tulisan sirine visual gede di layar
                cv2.putText(frame, "ALARM AKTIF!", (50, 150), cv2.FONT_HERSHEY_DUPLEX, 2.5, warna_status, 6)
                # Gambar garis merah nyala nyambungin objek (Lock Target visual)
                cv2.line(frame, (bx + int(bw/2), by), (bx + int(bw/2), by + bh), warna_status, 4)
                cv2.line(frame, (bx, by + int(bh/2)), (bx + bw, by + int(bh/2)), warna_status, 4)
            else:
                # Gambar kotak hijau kalau objek aman
                cv2.rectangle(frame, (bx, by), (bx+bw, by+bh), warna_status, 2)
                cv2.putText(frame, "Benda Aman", (bx, by - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, warna_status, 2)

        # Tulis Status
        cv2.putText(frame, status_teks, (50, 90), cv2.FONT_HERSHEY_DUPLEX, 1.2, warna_status, 3)

        cv2.imshow('Radar Anti-Narkotika (Simulasi)', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()