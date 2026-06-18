from gtts import gTTS

# Bikin suara sukses
teks_aman = "Aurat sudah aman, silakan masuk."
suara = gTTS(text=teks_aman, lang='id', slow=False)
suara.save("suara_aman.mp3")
print("File 'suara_aman.mp3' berhasil dibuat!")