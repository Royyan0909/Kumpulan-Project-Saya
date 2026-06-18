import cv2
import mediapipe as mp
import numpy as np

def dapatkan_kordinat(landmark, w, h):
    kordinat = {}
    for id, lm in enumerate(landmark.landmark):
        if lm.visibility > 0.4:
            kordinat[id] = (int(lm.x * w), int(lm.y * h))
    return kordinat

def main():
    mp_pose = mp.solutions.pose
    # Gw turunin nilai confidence-nya biar dia lebih maksa nyari badan lu walaupun posenya aneh
    pose = mp_pose.Pose(min_detection_confidence=0.4, min_tracking_confidence=0.4, enable_segmentation=True)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cv2.namedWindow('Sensor Pintu Masjid', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Sensor Pintu Masjid', 1280, 720)

    mode_gate = "PEREMPUAN"

    print("=== SISTEM SMART MOSQUE V5 (ANTI-BLIND SPOT) ===")
    print("Tekan 'L' untuk Mode Pintu Laki-Laki.")
    print("Tekan 'P' untuk Mode Pintu Perempuan.")
    print("Tekan 'Q' untuk keluar.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        hasil = pose.process(rgb_frame)

        status_teks = f"GATE {mode_gate}: MENDETEKSI..."
        warna_status = (255, 255, 0) 
        peringatan = ""

        # Rentang warna kulit (gw perluas dikit ke arah gelap karena pencahayaan lu agak redup)
        lower_skin = np.array([0, 15, 30], dtype=np.uint8)
        upper_skin = np.array([25, 255, 255], dtype=np.uint8)
        mask_kulit = cv2.inRange(hsv_frame, lower_skin, upper_skin)
        
        # Filter noise biar tembok atau bayangan gak dianggap kulit
        kernel = np.ones((5,5), np.uint8)
        mask_kulit = cv2.morphologyEx(mask_kulit, cv2.MORPH_OPEN, kernel)

        # KONDISI 1: RANGKA KETEMU (JALAN NORMAL KAYA V4)
        if hasil.pose_landmarks and hasil.segmentation_mask is not None:
            kordinat = dapatkan_kordinat(hasil.pose_landmarks, w, h)
            siluet_tubuh = (hasil.segmentation_mask > 0.5).astype(np.uint8) * 255
            mask_aurat = np.zeros((h, w), dtype=np.uint8)

            if mode_gate == "LAKI-LAKI":
                if 23 in kordinat and 24 in kordinat:
                    y_pusar = int((kordinat[23][1] + kordinat[24][1]) / 2) - 40
                    y_bawah = h 
                    if 25 in kordinat and 26 in kordinat:
                        y_bawah = int((kordinat[25][1] + kordinat[26][1]) / 2) + 60
                    
                    cv2.rectangle(mask_aurat, (0, y_pusar), (w, y_bawah), 255, -1)
                    mask_aurat = cv2.bitwise_and(mask_aurat, siluet_tubuh)

            elif mode_gate == "PEREMPUAN":
                mask_aurat = siluet_tubuh.copy()

                if 0 in kordinat and 11 in kordinat and 12 in kordinat:
                    jarak_leher = abs(((kordinat[11][1] + kordinat[12][1]) / 2) - kordinat[0][1])
                    radius_wajah = int(jarak_leher * 0.9)
                    cv2.circle(mask_aurat, kordinat[0], radius_wajah, 0, -1) 

                if 15 in kordinat: cv2.circle(mask_aurat, kordinat[15], 60, 0, -1)
                if 16 in kordinat: cv2.circle(mask_aurat, kordinat[16], 60, 0, -1)

            kulit_di_aurat = cv2.bitwise_and(mask_kulit, mask_aurat)
            total_pixel_sensor = cv2.countNonZero(mask_aurat)
            pixel_kulit = cv2.countNonZero(kulit_di_aurat)
            
            persen_terbuka = 0
            if total_pixel_sensor > 0:
                persen_terbuka = (pixel_kulit / total_pixel_sensor) * 100

            if persen_terbuka > 4.0:
                warna_status = (0, 0, 255) 
                status_teks = f"AKSES DITOLAK ({mode_gate})"
                peringatan = "AURAT TERBUKA! HARAP TUTUP SEBELUM MASUK."
                frame[kulit_di_aurat > 0] = [0, 0, 255] 
            else:
                warna_status = (0, 255, 0) 
                status_teks = f"AKSES DITERIMA ({mode_gate})"
                peringatan = "AURAT AMAN. SILAKAN MASUK."

            for id, titik in kordinat.items():
                cv2.circle(frame, titik, 4, (255, 255, 255), -1)

            cv2.putText(frame, f"Area Terekspos: {persen_terbuka:.1f}%", (20, h - 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # KONDISI 2: RANGKA HILANG (MUKA KEPOTONG/JONGKOK PARAH) -> MODE BUTA DARURAT
        else:
            status_teks = f"GATE {mode_gate}: MENCARI RANGKA (MODE BUTA)"
            warna_status = (0, 165, 255) # Teks warna orange
            
            total_pixel_kulit = cv2.countNonZero(mask_kulit)
            luas_layar = w * h
            persen_kulit_layar = (total_pixel_kulit / luas_layar) * 100

            # Kalau MediaPipe gagal nemu rangka, tapi ada bongkahan warna kulit > 2% dari luas layar
            # Langsung kita hajar sikat sebagai pelanggaran (kalau di Gate Perempuan)
            if mode_gate == "PEREMPUAN" and persen_kulit_layar > 2.0:
                warna_status = (0, 0, 255) 
                status_teks = f"AKSES DITOLAK (FALLBACK)"
                peringatan = "KULIT TERDETEKSI SAAT RANGKA HILANG!"
                frame[mask_kulit > 0] = [0, 0, 255] # Warnain merah kulitnya
            
            cv2.putText(frame, f"Deteksi Kulit Darurat: {persen_kulit_layar:.1f}%", (20, h - 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

        # UI Teks di Layar
        cv2.putText(frame, status_teks, (30, 60), cv2.FONT_HERSHEY_DUPLEX, 1.2, warna_status, 3)
        if peringatan:
            cv2.rectangle(frame, (25, 80), (1050, 140), (0, 0, 0), -1)
            cv2.putText(frame, peringatan, (30, 120), cv2.FONT_HERSHEY_SIMPLEX, 1.0, warna_status, 3)

        cv2.putText(frame, "[L] Gate Laki-laki | [P] Gate Perempuan", (w - 500, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.imshow('Sensor Pintu Masjid', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('l'):
            mode_gate = "LAKI-LAKI"
        elif key == ord('p'):
            mode_gate = "PEREMPUAN"

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()