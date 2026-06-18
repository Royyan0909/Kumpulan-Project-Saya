import speech_recognition as sr
import pyttsx3
import time

# --- INISIALISASI SUARA ROBOT (TEXT-TO-SPEECH) ---
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for voice in voices:
    if "indonesia" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break
engine.setProperty('rate', 150) # Kecepatan ngomong

def ngomong(teks):
    print(f"🤖 AI: {teks}")
    engine.say(teks)
    engine.runAndWait()

def main():
    r = sr.Recognizer()
    # Aktifin mode dinamis biar AI bisa bedain mana suara background (noise) mana suara lu
    r.dynamic_energy_threshold = True 
    
    target_ayat = [
        {"ayat": 1, "kunci": ["بسم", "الله", "الرحمن", "الرحيم"]}, # Bismillah
        {"ayat": 2, "kunci": ["الحمد", "لله", "رب", "العالمين"]}  # Alhamdulillah
    ]

    print("=== SISTEM AI KOREKSI AL-FATIHAH ===")
    print("Sistem sedang kalibrasi mic... Harap diam sebentar (3 detik).")
    
    with sr.Microphone() as source:
        # Durasi kalibrasi dipanjangin dikit biar dia beneran hafal noise di kamar lu
        r.adjust_for_ambient_noise(source, duration=3) 
        print("\nMic siap! Sistem sudah paham kondisi suara ruangan.")

        for item in target_ayat:
            ayat_selesai = False
            
            # Pake loop biar kalau gagal/salah, lu disuruh ulang ayat yang sama
            while not ayat_selesai:
                print(f"\n>>> Silakan baca Ayat {item['ayat']} <<<")
                try:
                    # timeout=None bikin dia sabar nunggu lu sampe beneran ngomong
                    # phrase_time_limit=10 batesin rekaman 10 detik aja setelah lu mulai ngomong
                    audio = r.listen(source, timeout=None, phrase_time_limit=10)
                    
                    print("Menganalisis suara ke server...")
                    hasil_teks = r.recognize_google(audio, language="ar-SA")
                    print(f"Yang terdeteksi AI: {hasil_teks}")
                    
                    # Cek kata kunci
                    kata_benar = 0
                    for kata in item["kunci"]:
                        if kata in hasil_teks:
                            kata_benar += 1
                    
                    # Toleransi kelulusan
                    if kata_benar >= len(item["kunci"]) - 1:
                        ngomong("Alhamdulillah, bacaan benar.")
                        ayat_selesai = True # Lolos, lanjut ke ayat berikutnya!
                    else:
                        ngomong("Maaf, ada bacaan yang kurang tepat. Mari kita ulangi ayat ini.")
                        # Karena ayat_selesai masih False, loop bakal ngulang ayat ini

                except sr.UnknownValueError:
                    # Nah ini solusinya! Kalau cuma nangkap suara kresek/nggak jelas, 
                    # dia ga bakal bilang salah, tapi minta diulang.
                    ngomong("Suara kurang jelas atau terpotong. Tolong ulangi.")
                except sr.RequestError:
                    print("Gagal konek ke server Google. Cek internet bro!")
                    break
            
            time.sleep(1) # Jeda dikit sebelum lanjut ayat selanjutnya

    print("\n=== SESI NGAJI SELESAI ===")

if __name__ == "__main__":
    main()