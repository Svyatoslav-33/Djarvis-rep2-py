# Настройки моделей LLM
MODEL_PARAMS = {
    "deepseek": {
        "max_tokens": 2048,
        "temperature": 0.7,
        "top_p": 0.95
    },
    "gemini": {
        "max_tokens": 4096,
        "temperature": 0.6,
        "top_p": 0.9
    },
    "claude": {
        "max_tokens": 2048,
        "temperature": 0.5,
        "top_p": 0.85
    }
}

# Приоритет моделей
MODEL_PRIORITY = ["deepseek", "gemini", "claude"]

# config/models_config.py
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"  # Проверьте актуальный URL в документации
