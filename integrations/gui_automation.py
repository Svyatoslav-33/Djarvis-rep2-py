# integrations/gui_automation.py
import time
import logging
import pywinauto 
from pywinauto import Application, findwindows
from pywinauto.keyboard import send_keys
from pywinauto.controls.hwndwrapper import InvalidWindowHandle
from modules.automation.screen_automation import ScreenAutomator
from pywinauto.controls.hwndwrapper import InvalidWindowHandle


class ScreenManager:
    def __init__(self, app_name=None):
        self.app = None
        self.window = None
        self.logger = logging.getLogger('ScreenManager')
        
        if app_name:
            self.connect_to_app(app_name)

    def connect_to_app(self, app_name: str, timeout: int = 10) -> bool:
        """Подключение к приложению по имени"""
        try:
            self.app = Application().connect(title_re=app_name, timeout=timeout)
            self.window = self.app.top_window()
            self.logger.info(f"Connected to {app_name}")
            return True
        except findwindows.ElementNotFoundError:
            self.logger.error(f"Application {app_name} not found")
            return False
        
class GUIAutomator(ScreenAutomator):
    def __init__(self, app_name=None, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.window = None
        self.app_name = app_name
        self.logger = logging.getLogger('GUIAutomator')
        
        if app_name:
            self.connect_to_app(app_name)

    def connect_to_app(self, app_name, timeout=15):
        """Подключение к запущенному приложению"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                self.app = Application(backend="uia").connect(title_re=app_name)
                self.window = self.app.window(title_re=app_name)
                self.window.set_focus()
                self.logger.info(f"Connected to {app_name}")
                return True
            except findwindows.ElementNotFoundError:
                time.sleep(1)
        self.logger.error(f"App {app_name} not found")
        return False

    def find_element(self, **criteria):
        """Поиск элемента по различным критериям"""
        try:
            return self.window.child_window(**criteria)
        except Exception as e:
            self.logger.error(f"Element not found: {str(e)}")
            return None

    def click_element(self, element, double_click=False):
        """Клик по элементу интерфейса"""
        try:
            if double_click:
                element.double_click_input()
            else:
                element.click_input()
            return True
        except InvalidWindowHandle:
            self.logger.error("Invalid window handle")
            return False

    def type_text_to_element(self, element, text, clear=False):
        """Ввод текста в элемент"""
        try:
            if clear:
                element.set_text('')
            element.type_keys(text, with_spaces=True)
            return True
        except Exception as e:
            self.logger.error(f"Text input failed: {str(e)}")
            return False

    def get_element_properties(self, element):
        """Получение свойств элемента"""
        props = {}
        try:
            props = {
                'class_name': element.class_name(),
                'automation_id': element.automation_id(),
                'name': element.element_info.name,
                'visible': element.is_visible(),
                'enabled': element.is_enabled(),
                'coordinates': element.rectangle()
            }
        except Exception as e:
            self.logger.error(f"Can't get properties: {str(e)}")
        return props

    def take_window_screenshot(self, save_path=None):
        """Скриншот активного окна приложения"""
        try:
            rect = self.window.rectangle()
            screenshot = self.take_screenshot(
                region=(rect.left, rect.top, rect.right, rect.bottom),
                save_path=save_path
            )
            return screenshot
        except Exception as e:
            self.logger.error(f"Window screenshot failed: {str(e)}")
            return None

    def close_application(self):
        """Закрытие подключенного приложения"""
        try:
            self.app.kill()
            self.logger.info("Application closed")
            return True
        except Exception as e:
            self.logger.error(f"Can't close app: {str(e)}")
            return False

# Пример использования
if __name__ == "__main__":
    from config import settings
    
    logging.basicConfig(level=settings.LOG_LEVEL)
    automator = GUIAutomator(confidence=0.9)
    
    if automator.connect_to_app("Calculator"):
        # Поиск кнопки
        button = automator.find_element(
            title="7",
            control_type="Button"
        )
        
        if button:
            # Клик и ввод текста
            automator.click_element(button)
            automator.type_text("123")
            
            # Получение свойств
            props = automator.get_element_properties(button)
            print(f"Button properties: {props}")
            
            # Скриншот
            automator.take_window_screenshot("calc_screenshot.png")
            
        automator.close_application()
