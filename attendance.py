import pyautogui
import pytesseract
import cv2
import time
import keyboard
import numpy as np

# Windows Tesseract Yolu
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- AYARLAR ---
# Chat kutusunun ekranındaki yerini (x, y, genişlik, yükseklik) olarak piksel cinsinden ayarla.
# Windows ekran çözünürlüğün neyse (örn: 1920x1080) tam nokta atışı koordinat vermen gerekir.
CHAT_BOX_REGION = (1500, 600, 400, 300) 
TARGET_WORD = "here"
REQUIRED_COUNT = 6
MY_MESSAGE = "here"

print("🚀 Windows 11 Botu çalışıyor... Durdurmak için 'q' tuşuna bas.")

while True:
    if keyboard.is_pressed('q'):
        print("Bot kapatıldı.")
        break

    # 1. Chat bölgesinin anlık fotoğrafını çek
    screenshot = pyautogui.screenshot(region=CHAT_BOX_REGION)
    
    # 2. Görseli işle (Siyah-beyaz yaparak OCR başarısını uçuruyoruz)
    img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Hata ayıklama için: Botun tam olarak nereyi okuduğunu görmek istersen alttaki satırın yorumunu kaldır
    # cv2.imwrite('bot_ne_goruyor.png', gray)
    
    # 3. Görseldeki metinleri oku
    text = pytesseract.image_to_string(gray, lang='eng').lower()
    
    # 4. Kaç kişi "here" yazmış say
    here_count = text.count(TARGET_WORD)
    print(f"Anlık tespit edilen '{TARGET_WORD}' sayısı: {here_count}")
    
    # 5. Eğer 6 veya daha fazla kişi yazdıysa sisteme çök!
    if here_count >= REQUIRED_COUNT:
        print(f"🔥 Baraj aşıldı ({here_count} kişi)! Yoklama veriliyor...")
        
        # Chat'in mesaj yazma alanına tıkla (Kendi ekranına göre ayarla)
        pyautogui.click(x=1700, y=950) 
        time.sleep(0.2)
        
        # Mesajı yapıştır ve gönder
        pyautogui.write(MY_MESSAGE)
        pyautogui.press('enter')
        
        print("✅ Mesaj gönderildi! Bot 5 dakika uyku moduna geçiyor...")
        time.sleep(300) # 5 dakika kilit koy ki spam yapmasın
        
    time.sleep(3) # Her 3 saniyede bir ekranı kontrol et