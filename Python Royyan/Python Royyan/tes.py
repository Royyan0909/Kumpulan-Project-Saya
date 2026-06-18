import cv2
import face_recognition

# ==========================================
# KONFIGURASI AKURASI (Bisa lu ubah-ubah)
# ==========================================
# TOLERANCE: Semakin kecil = Semakin ketat (contoh: 0.4). Semakin besar = Semakin longgar (contoh: 0.6).
TOLERANCE = 0.5 

# UPSAMPLE: Fitur zoom-in digital. 
# Bikin jadi 2 atau 3 biar wajah sekecil apapun di KTP bisa kedeteksi. 
# (Hati-hati, makin besar angkanya, program makin berat/ngelag pas scan KTP)
UPSAMPLE_ID = 2 
# ==========================================

def main():
    cap = cv2.VideoCapture(0)
    
    # Set resolusi kamera biar lebih tajam (Opsional, tergantung webcam lu)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    id_face_encoding = None
    step = "SCAN_ID" 

    print("=== SISTEM VERIFIKASI IDENTITAS V2 ===")
    print("Tekan 'C' untuk memindai foto pada Kartu Identitas.")
    print("Tekan 'R' untuk mengulang dari awal (Reset).")
    print("Tekan 'Q' untuk keluar.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Gagal membuka kamera bro!")
            break

        frame = cv2.flip(frame, 1)

        if step == "SCAN_ID":
            cv2.putText(frame, "Tunjukkan ID Card & Tekan 'C'", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow('Sistem Akses Ruangan', frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('c'):
                print("Memproses ID Card (Mencari wajah kecil)...")
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # UPDATE PENTING: Tambahin upsample biar wajah di KTP yg kecil bisa ketemu
                face_locations = face_recognition.face_locations(rgb_frame, number_of_times_to_upsample=UPSAMPLE_ID)

                if len(face_locations) > 0:
                    id_face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    print("✅ Foto di ID Card berhasil dipindai! Jauhkan ID Card, arahkan wajah asli ke kamera.")
                    step = "VERIFY_FACE"
                else:
                    print("❌ Gagal! Pastikan tidak ada pantulan cahaya (silau) di KTP dan wajah terlihat jelas.")

        elif step == "VERIFY_FACE":
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Deteksi wajah live (nggak perlu di-upsample biar nggak ngelag)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                
                # Bandingkan wajah asli dengan ID pakai variabel TOLERANCE
                matches = face_recognition.compare_faces([id_face_encoding], face_encoding, tolerance=TOLERANCE)
                
                # Hitung jarak wajah (Face Distance) buat ngelihat seberapa akurat persentasenya
                face_distances = face_recognition.face_distance([id_face_encoding], face_encoding)
                best_match_index = 0 # Karena kita cuma pakai 1 ID
                
                color = (0, 0, 255) 
                text = "AKSES DITOLAK"

                if matches[best_match_index]:
                    color = (0, 255, 0)
                    # Menampilkan tingkat kecocokan (Semakin kecil face_distance = Semakin mirip)
                    akurasi = round((1 - face_distances[best_match_index]) * 100)
                    text = f"COCOK ({akurasi}%) - MASUK"

                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, text, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            cv2.putText(frame, "Mencocokkan Wajah... (Tekan 'R' untuk Ulang)", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.imshow('Sistem Akses Ruangan', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('r'):
            step = "SCAN_ID"
            id_face_encoding = None
            print("🔄 Sistem di-reset.")
        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()