# core/voice.py
import speech_recognition as sr

class VoiceHandler:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        
    def listen(self):
        with sr.Microphone() as source:
            print("Слушаю...")
            audio = self.recognizer.listen(source)
            try:
                text = self.recognizer.recognize_google(audio, language='ru-RU')
                print(f"Вы сказали: {text}")
                self.process_command(text)
            except:
                print("Не удалось распознать речь")
                
    def process_command(self, text):
        if "открой браузер" in text:
            self.browser.open_browser()
        elif "открой телеграм" in text:
            self.browser.open_telegram()
