import random
from .base_model import BaseLLM

class FreeLocalModel(BaseLLM):
    """
    Полностью офлайн генератор.
    Генерирует понятные посты/ответы по темам: Python, HTML, CSS, SQL, JavaScript.
    Без API-ключей, быстро работает на слабом ПК.
    """

    def init(self, style: str = "обучающий", max_len: int = 400):
        super().init()
        self.style = style
        self.max_len = max_len

        # Шаблоны: задачки, функции, примеры, советы, ошибки (по 6 темам)
        self.posts = {
            'python': {
                'задача': """🐍 PYTHON: ЗАДАЧА ДЛЯ НОВИЧКОВ
Поменяй местами значения a и b без временной переменной:
`python
a, b = b, a

💡 Это распаковка кортежей — коротко и удобно! #Python #Задачи""",
                'функция': """📚 PYTHON: ФУНКЦИЯ ДНЯ — len()
Считает длину объекта:

Python


len("Привет")   # 6
len([1,2,3])    # 3
len({'a':1})    # 1

💡 Работает со строками, списками, словарями и др. #Python #Основы""",
                'пример': """🎯 PYTHON: ПРИМЕР ЦИКЛА for
Повторяем действие 5 раз:

Python


for i in range(5):
    print(i) # 0..4

💡 Полезно для перебора списков и генерации данных. #Python #Примеры""",
                'совет': """💡 PYTHON: СОВЕТ — f-строки
Пишем читаемо:

Python


name = "Аня"
print(f"Привет, {name}!")

✅ Понятнее, чем конкатенация строк. #Python #Советы""",
                'ошибка': """⚠️ PYTHON: ОШИБКА НОВИЧКОВ
Нельзя так:

Python


if x = 5: # Ошибка

Должно быть:

Python


if x == 5:

= — присваивание, == — сравнение. #Python #Ошибки"""
            },
            'html': {
                'задача': """🌐 HTML: ЗАДАЧА — СПИСОК
Собери маркированный список:

Markup


<ul>
  <li>Пункт</li>
  <li>Ещё пункт</li>
</ul>

💡 ul/li — базовая структура списков. #HTML #Списки""",
                'функция': """🏷️ HTML: ТЕГ ДНЯ — 
Создаём ссылку:

Markup


<a href="https://example.com" target="_blank">Перейти</a>

💡 target="_blank" — открыть в новой вкладке. #HTML #Ссылки""",
                'пример': """🧱 HTML: ПРИМЕР — БЛОК <div></div>

Markup


<div class="card">Мой первый блок</div>

💡 <div> — контейнер для группировки элементов. #HTML #Разметка""",
                'совет': """💡 HTML: СОВЕТ — СЕМАНТИКА
Используй семантические теги:

Markup


<header>...</header>
<nav>...</nav>
<main>...</main>
<footer>...</footer>

✅ Понятнее для людей и поисковиков. #HTML #Семантика""",
                'ошибка': """⚠️ HTML: ОШИБКА — НЕЗАКРЫТЫЕ ТЕГИ
Так нельзя:

Markup


<p>Текст

Нужно:

Markup


<p>Текст</p>

🔧 Закрывай теги — меньше багов! #HTML #Ошибки"""
            },
            'css': {
                'задача': """🎨 CSS: ЗАДАЧА — ЦЕНТРИРОВАНИЕ
Центр по горизонтали и вертикали:

CSS


.container{
  display:flex;
  justify-content:center;
  align-items:center;
}

💡 Flexbox решает 90% кейсов выравнивания. #CSS #Flexbox""",
                'функция': """✨ CSS: ПСЕВДОКЛАСС — :hover
Эффект при наведении:

CSS


button:hover{
  background:#4e9;
  transform:scale(1.05);
}

💡 Живо и заметно! #CSS #Hover""",
                'пример': """🌈 CSS: ГРАДИЕНТ

CSS


.hero{
  background:linear-gradient(45deg,#FF6B6B,#4ECDC4);
}

💡 Красиво и просто, меняй цвета под тему. #CSS #Дизайн""",
                'совет': """💡 CSS: ПЕРЕМЕННЫЕ
Заведи тему:

CSS


:root{ --primary:#4ECDC4; }
.btn{ background:var(--primary); }

✅ Легко поддерживать и менять стиль. #CSS #Variables""",
                'ошибка': """⚠️ CSS: ОШИБКА — СЕЛЕКТОРЫ
Путают теги и классы:

CSS


header { ... }   /* тег */
.header { ... } /* класс (точка!) */

💡 Будь внимателен к синтаксису. #CSS #Ошибки"""
            },
            'sql': {
                'задача': """📊 SQL: ЗАДАЧА — ВЫБОРКА
Найди пользователей старше 18:

SQL


SELECT * FROM users
WHERE age > 18;

💡 Простая фильтрация с WHERE. #SQL #Запросы""",
                'функция': """🔎 SQL: COUNT и DISTINCT
Подсчёты:

SQL


SELECT COUNT(*) FROM users;
SELECT COUNT(DISTINCT city) FROM users;

💡 DISTINCT убирает повторы. #SQL #Аналитика""",
                'пример': """🧮 SQL: GROUP BY
Сколько людей в каждом городе:

SQL


SELECT city, COUNT(*) AS cnt
FROM users
GROUP BY city
ORDER BY cnt DESC;

💡 Основа отчётов. #SQL #GroupBy""",
                'совет': """💡 SQL: LIMIT ДЛЯ ТЕСТОВ
Не выгружай всё:

SQL


SELECT * FROM big_table
LIMIT 10;

💡 Экономит ресурсы и время. #SQL #Оптимизация"""
            },
            # --- Новая тема: JavaScript ---
            'javascript': {
                'задача': """💻 JAVASCRIPT: ЗАДАЧА — ПЕРЕМЕННЫЕ
Объяви переменную `count` со значением 10:

JavaScript


let count = 10;

💡 `let` для изменяемых переменных, `const` для неизменяемых. #JavaScript #Переменные""",
                'функция': """🚀 JAVASCRIPT: ФУНКЦИЯ — console.log()
Вывод информации в консоль:

JavaScript


let message = "Привет, мир!";
console.log(message);

💡 Незаменима для отладки. #JavaScript #Отладка""",
                'пример': """✨ JAVASCRIPT: ПРИМЕР СОБЫТИЯ CLICK
Реакция на нажатие кнопки:

HTML


<button id="myButton">Нажми меня</button>

JavaScript


const button = document.getElementById('myButton');
button.addEventListener('click', () => {
  alert('Кнопка нажата!');
});

💡 Интерактивность веб-страниц. #JavaScript #События""",
                'совет': """💡 JAVASCRIPT: СОВЕТ — ОБРАБОТКА МАССИВОВ
Используй `map` и `filter`:

JavaScript


const numbers = [1, 2, 3, 4, 5];
const doubled = numbers.map(n => n * 2);       // [2, 4, 6, 8, 10]
const evens = numbers.filter(n => n % 2 === 0); // [2, 4]

✅ Коротко и декларативно. #JavaScript #Массивы""",
                'ошибка': """⚠️ JAVASCRIPT: ОШИБКА — ТИПЫ ДАННЫХ
Путаница строк и чисел:

JavaScript


let result = "5" + 2; // "52" (конкатенация)
let resultNum = Number("5") + 2; // 7 (сложение)

💡 Будь внимателен к типам при операциях. #JavaScript #Типы"""
            }
        }

        # Добавляем расширенный контент для существующих тем
        self.posts['python']['более_сложная_задача'] = """🐍 PYTHON: ПРОДВИНУТАЯ ЗАДАЧА — ЗАМЫКАНИЯ
Функция, которая создает другую функцию:

Python


def multiplier(factor):
    def multiply(number):
        return number * factor
    return multiply

double = multiplier(2)
print(double(5)) # 10

💡 Замыкания используются для создания фабрик функций и сохранения состояния. #Python #Замыкания"""

        self.posts['html']['дополнительный_тег'] = """🏷️ HTML: ТЕГ ДЛЯ ИЗОБРАЖЕНИЙ — 
Вставляем картинку:

Markup


<img src="image.jpg" alt="Описание изображения">

💡 `alt` — важный атрибут доступности. #HTML #Изображения"""

        self.posts['css']['дополнительный_стиль'] = """🎨 CSS: ФЛЕКСБОКС — РАСПРЕДЕЛЕНИЕ
Равномерное распределение элементов:

CSS


.container {
  display: flex;
  justify-content: space-around; /* или space-between, space-evenly */
}

💡 Гибкое управление раскладкой. #CSS #Flexbox #Layout"""

        self.posts['sql']['дополнительный_запрос'] = """📊 SQL: JOIN — СОЕДИНЕНИЕ ТАБЛИЦ
Получаем данные из двух таблиц:

SQL


SELECT users.name, orders.product
FROM users
JOIN orders ON users.id = orders.user_id;

💡 Объединяем связанные данные. #SQL #JOIN #Связи"""


    def generate_post(self, topic: str = None, post_type: str = None) -> str:
        """
        Генерирует пост.
        Args:
            topic (str, optional): Тема поста (например, 'python', 'html').
                                    Если None, выбирается случайно.
            post_type (str, optional): Тип поста (например, 'задача', 'функция').
                                        Если None, выбирается случайно.
        Returns:
            str: Сгенерированный пост.
        """
        if not topic or topic not in self.posts:
            topic = random.choice(list(self.posts.keys()))

        available_post_types = list(self.posts[topic].keys())
        if not post_type or post_type not in available_post_types:
            post_type = random.choice(available_post_types)

        # Формируем пост с учетом стиля и максимальной длины (хотя здесь статичные тексты)
        post_content = self.posts[topic][post_type]

        # Можно добавить логику, чтобы подстраивать 'style' и 'max_len',
        # но для статичных постов это не так актуально.
        # Для более сложных реализаций, где тексты генерируются динамически,
        # эти параметры были бы более полезны.

        return post_content

    def generate(self, prompt: str) -> str:
        """
        Генерирует ответ на основе промпта.
        Сейчас реализовано как выбор поста, но может быть расширено.
        """
        # Простая реализация: пытаемся разобрать промпт на тему и тип поста
        prompt_parts = prompt.lower().split()
        topic = None
        post_type = None

        # Поиск темы
        for t in self.posts.keys():
            if t in prompt_parts:
                topic = t
                break

        # Поиск типа поста
        available_types = ['задача', 'функция', 'пример', 'совет', 'ошибка', 'более_сложная_задача', 'дополнительный_тег', 'дополнительный_стиль', 'дополнительный_запрос']
        for pt in available_types:
            if pt in prompt_parts:
                post_type = pt
                break

        # Если ничего не найдено, возвращаем сообщение об ошибке или случайный пост
        if not topic and not post_type:
             # Если в промпте есть слово "код", пытаемся понять, о чем речь
            if "код" in prompt_parts or "python" in prompt_parts or "html" in prompt_parts or "css" in prompt_parts or "sql" in prompt_parts or "javascript" in prompt_parts:
                 return f"Я могу генерировать посты по темам: {', '.join(self.posts.keys())}. Укажите тему и тип поста, например: '/generate python задача' или '/generate html пример'."
            else:
                return "Пожалуйста, уточните, какой пост вы хотите получить. Например: '/generate python функция' или '/generate javascript совет'."

        return self.generate_post(topic=topic, post_type=post_type)

# --- Пример использования (для тестирования) ---
if __name__ == "__main__":
    model = FreeLocalModel()
    model.init()

    print("--- Случайный пост ---")
    print(model.generate_post())
    print("\n" + "="*30 + "\n")

    print("--- Пост по теме и типу ---")
    print(model.generate("python функция"))
    print("\n" + "="*30 + "\n")

    print("--- Пост с новым типом ---")
    print(model.generate("python более_сложная_задача"))
    print("\n" + "="*30 + "\n")

    print("--- Пост с новой темой ---")
    print(model.generate("javascript ошибка"))
    print("\n" + "="*30 + "\n")

    print("--- Запрос с командой ---")
    print(model.generate("/generate html пример"))
    print("\n" + "="*30 + "\n")

    print("--- Запрос без темы/типа ---")
    print(model.generate("расскажи про код"))
    print("\n" + "="*30 + "\n")