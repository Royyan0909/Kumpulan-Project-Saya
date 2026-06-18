import cv2
import numpy as np
import pyaudio
import struct
import time # Tambah library waktu buat ngitung cooldown

# --- KONFIGURASI AUDIO ---
CHUNK = 1024 
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
THRESHOLD = 5000 # Ambang batas suara (sesuaikan kalau kurang sensitif)

p = pyaudio.PyAudio()
stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

# --- KONFIGURASI VIDEO ---
cap = cv2.VideoCapture(0)
camera_active = True

# --- VARIABEL COOLDOWN ---
last_clap_time = 0      # Waktu terakhir kali tepuk
cooldown_duration = 1.0 # Jeda 1 detik sebelum bisa tepuk lagi

print("=== SISTEM AKTIF ===")
print("Tepuk tangan sekali untuk matiin/nyalain kamera.")

while True:
    # 1. Baca Data Suara
    try:
        data = stream.read(CHUNK, exception_on_overflow=False)
        shorts = struct.unpack("%dh" % (CHUNK), data)
        max_vol = max(shorts)
    except Exception as e:
        max_vol = 0

    # 2. Ambil waktu sekarang
    current_time = time.time()

    # 3. Cek Tepukan dengan syarat Cooldown
    # Kalau volume tembus DAN jarak dari tepukan terakhir udah lewat 1 detik
    if max_vol > THRESHOLD and (current_time - last_clap_time) > cooldown_duration:
        camera_active = not camera_active # Ubah status kamera
        last_clap_time = current_time     # Catat waktu tepukan ini
        
        status_txt = "NYALA" if camera_active else "MATI (STANDBY)"
        print(f"[{time.strftime('%H:%M:%S')}] Tepukan Valid! Kamera -> {status_txt} | Volume: {max_vol}")

    # 4. Kontrol OpenCV
    ret, frame = cap.read()
    if not ret: break

    if camera_active:
        cv2.putText(frame, "STATUS: LIVE", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Camera Control", frame)
    else:
        black_screen = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(black_screen, "CAMERA OFF (STANDBY)", (120, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.imshow("Camera Control", black_screen)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- CLEAN UP ---
cap.release()
cv2.destroyAllWindows()
stream.stop_stream()
stream.close()
p.terminate()