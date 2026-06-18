from gtts import gTTS
suara = gTTS(text="Peringatan! Tutup aurat kamu sebelum masuk.", lang='id', slow=False)
suara.save("suara_ai.mp3")
print("Sukses bikin mp3!")