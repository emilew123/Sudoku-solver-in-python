import ast
import os
from PIL import Image

# HATA ÖNLEYİCİ: Google kütüphanesi yoksa.
try:
    from google import genai
    HAS_GOOGLE_LIB = True
except ImportError:
    HAS_GOOGLE_LIB = False
    print("UYARI: 'google-genai' kütüphanesi bulunamadı. API özellikleri çalışmayacak.")

# --- API AYARLARI ---
API_KEY = "AIzaSyCATij8149OmOJNLwsESxrig46RRLk2FVQ"

def get_sudoku_from_image(image_path):
    """
    Resim yolunu alır, API'ye sorar, 9x9 Python listesi döner.
    Bu fonksiyon GUI tarafından çağırılır.
    """
    if not HAS_GOOGLE_LIB:
        print("HATA: Google kütüphanesi yüklü değil. API kullanılamaz.")
        return None

    try:
        # Client oluştur
        client = genai.Client(api_key=API_KEY)
        
        # Resmi aç
        try:
            img = Image.open(image_path)
        except Exception as e:
            print(f"Resim açma hatası: {e}")
            return None

        # Prompt
        prompt = "Bu görseli sadece 9x9 bir Python listesine (matrise) çevir. Boşluklar için 0 kullan. Sadece listeyi ver, markdown veya 'python' yazısı ekleme."

        print("Google Gemini API'ye bağlanılıyor...")
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=[prompt, img]
        )

        # Gelen metni temizle ve listeye çevir
        text_response = response.text.replace("json", "").replace("python", "").replace("```", "").strip()
        sudoku_board = ast.literal_eval(text_response)

        # Kontrol et:
        if isinstance(sudoku_board, list) and len(sudoku_board) == 9:
            return sudoku_board
        else:
            return None

    except Exception as e:
        print(f"API Hatası: {e}")
        return None