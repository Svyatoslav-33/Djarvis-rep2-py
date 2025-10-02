# models/model_manager.py
import logging
from typing import Dict, Optional
from .base_model import BaseLLM
from .free_local_model import FreeLocalModel
# Заглушки (оставлены для совместимости)
from .deepseek_model import DeepSeekModel
from .gemini_model import GeminiModel
from .claude_model import ClaudeModel
from concurrent.futures import ThreadPoolExecutor, as_completed

class ModelManager:
    def __init__(self):
        # Только локальная модель реально работает
        self.models: Dict[str, BaseLLM] = {
            "local": FreeLocalModel(style="обучающий", max_len=420),
            # Оставлены ключи для совместимости, но они вернут заглушку
            "deepseek": DeepSeekModel(),
            "gemini": GeminiModel(),
            "claude": ClaudeModel(),
        }
        self.current_model = "local"
        self.executor = ThreadPoolExecutor(max_workers=2)
        self._init_logging()
        
    def _init_logging(self):
        self.logger = logging.getLogger('ModelManager')
        if not self.logger.handlers:
            self.logger.setLevel(logging.INFO)
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            ))
            self.logger.addHandler(handler)

    def switch_model(self, model_name: str) -> None:
        """Переключение текущей модели (local — основная)."""
        if model_name in self.models:
            self.current_model = model_name
            self.logger.info(f"Active model: {model_name.upper()}")
        else:
            raise ValueError(f"Model {model_name} not found. Available: {list(self.models.keys())}")

    def generate_response(self, prompt: str) -> Optional[str]:
        """Генерация ответа текущей моделью."""
        try:
            self.logger.info(f"[{self.current_model.upper()}] Processing...")
            response = self.models[self.current_model].generate_response(prompt)
            self.logger.info(f"[{self.current_model.upper()}] Done")
            return response
        except Exception as e:
            self.logger.error(f"[{self.current_model.upper()}] Error: {str(e)}")
            return None

    def get_all_responses(self, prompt: str, timeout: int = 15) -> Dict[str, str]:
        """
        Параллельно собрать ответы всех моделей.
        Реально полезен только 'local', остальные вернут заглушки.
        """
        results: Dict[str, str] = {}
        futures = {}

        for name, model in self.models.items():
            futures[self.executor.submit(self._safe_generate, model, prompt, name)] = name
            self.logger.info(f"[{name.upper()}] Task started")

        for future in as_completed(futures, timeout=timeout):
            name = futures[future]
            try:
                results[name] = future.result()
                self.logger.info(f"[{name.upper()}] OK")
            except Exception as e:
                results[name] = f"Error: {e}"
                self.logger.error(f"[{name.upper()}] FAIL: {e}")

        return results

    def _safe_generate(self, model: BaseLLM, prompt: str, name: str) -> str:
        try:
            return model.generate_response(prompt)
        except Exception as e:
            raise RuntimeError(f"Generation failed for {name}: {e}")

    def get_available_models(self) -> list:
        return list(self.models.keys())

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.executor.shutdown(wait=False)
        self.logger.info("ModelManager shutdown")

if __name__ == "__main__":
    mm = ModelManager()
    print("Single (local):")
    print(mm.generate_response("Сделай пример по Python: цикл for"))

    print("\nAll models:")
    res = mm.get_all_responses("объясни HTML тег <a> простыми словами")
    for k, v in res.items():
        print(f"\n{k}:\n{v[:300]}")
