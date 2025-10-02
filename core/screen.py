# core/screen.py
import cv2
import pytesseract
from PIL import Image

class ScreenController:
    def capture_screen(self):
        screenshot = cv2.VideoCapture(0)
        ret, frame = screenshot.read()
        cv2.imwrite("screenshot.png", frame)
        print("Скриншот сделан")
        
    def recognize_text(self):
        image = Image.open("screenshot.png")
        text = pytesseract.image_to_string(image, lang='rus')
        return text
