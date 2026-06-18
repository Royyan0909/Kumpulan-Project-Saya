import pygame
import time

pygame.mixer.init()
print("Memutar suara...")

try:
    # Ganti "suara_ai.mp3" dengan nama file lu kalau beda
    suara = pygame.mixer.Sound("suara_ai.mp3") 
    suara.play()
    time.sleep(4) # Tahan program 4 detik biar suaranya selesai muter
    print("Selesai! Kalau nggak kedengeran apa-apa, berarti volume/speaker laptop bermasalah.")
except Exception as e:
    print(f"Error bang: {e}")