# 🎨 AI Telegram-бот «Центр Красок #1»

Telegram-бот с AI-ассистентом, который отвечает на вопросы о компании «Центр Красок #1» на основе реальной информации с сайта.

---

## 📁 Структура проекта

```
centr_krasok_bot/
├── bot.py            # Основной файл бота
├── company_data.py   # База знаний о компании
├── requirements.txt  # Зависимости Python
└── README.md         # Эта инструкция
```

---

## ⚙️ Установка и запуск

### 1. Установить зависимости

```bash
pip install -r requirements.txt
```

### 2. Получить токены

**Telegram Bot Token:**
1. Открыть [@BotFather](https://t.me/BotFather) в Telegram
2. Команда `/newbot` → ввести имя и username бота
3. Скопировать полученный токен

**OpenRouter API Key:**
1. Зарегистрироваться на [openrouter.ai/keys](https://openrouter.ai/keys)
2. Нажать Create Key
3. Скопировать ключ (начинается с `sk-or-v1-`)

### 3. Установить переменные окружения

**Linux / macOS:**
```bash
export TELEGRAM_TOKEN="ваш_токен_от_BotFather"
export OPENROUTER_API_KEY="sk-or-v1-ваш_ключ"
```

**Windows (cmd):**
```cmd
set TELEGRAM_TOKEN=ваш_токен_от_BotFather
set OPENROUTER_API_KEY=sk-or-v1-ваш_ключ
```

**Windows (PowerShell):**
```powershell
$env:TELEGRAM_TOKEN="ваш_токен_от_BotFather"
$env:OPENROUTER_API_KEY=sk-or-v1-ваш_ключ
```

Или создайте файл `.env` (и используйте пакет `python-dotenv`):
```
TELEGRAM_TOKEN=ваш_токен
OPENROUTER_API_KEY=sk-or-v1-ваш_ключ
```

### 4. Запустить бота

```bash
python bot.py
```

---

## 🤖 Возможности бота

| Функция | Описание |
|---|---|
| **Чат без команд** | Пользователь пишет обычные сообщения, бот отвечает |
| **Контекст диалога** | Бот помнит до 10 последних сообщений в разговоре |
| **AI на основе данных** | Claude отвечает строго по базе знаний о компании |
| **Защита от галлюцинаций** | Системный промпт ограничивает ответы только данными компании |
| **Многоязычность** | Отвечает на русском, казахском или английском (по языку вопроса) |
| **Индикатор печати** | Показывает «печатает...» пока готовится ответ |
| **/start** | Приветствие и сброс истории диалога |
| **/reset** | Сброс контекста (начать новый диалог) |

---

## 💬 Примеры вопросов

- «Чем занимается компания?»
- «Какие бренды красок есть в продаже?»
- «Где находится офис в Алматы?»
- «Вы делаете доставку?»
- «Есть ли программа для дизайнеров?»
- «Какой режим работы магазина?»
- «Сколько оттенков можно подобрать при колеровке?»
- «Кто клиенты компании?»

---

## 🏗️ Архитектура

```
Пользователь (Telegram)
        ↓
  python-telegram-bot
        ↓
  bot.py (обработчик сообщений)
        ↓ (история диалога + системный промпт)
  OpenRouter API Key
        ↓ (ответ только на основе базы знаний)
  Ответ пользователю
```

### Ключевые решения:
- **`company_data.py`** — структурированная база знаний, подготовленная вручную из сайта
- **Системный промпт** — инструктирует Claude отвечать ТОЛЬКО по базе знаний, предотвращая галлюцинации
- **История диалога (in-memory)** — храним список сообщений на пользователя, ограниченный 10 сообщениями
- **Обрезка истории** — при переполнении удаляем старые сообщения, сохраняя контекст

---

## 🚀 Деплой (production)

### Вариант 1: Railway.app (бесплатно)
1. [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Добавить переменные окружения в Settings → Variables
3. Готово!

### Вариант 2: VPS (Ubuntu)
```bash
# Установить зависимости
pip install -r requirements.txt

# Запустить через screen или systemd
screen -S bot
python bot.py
# Ctrl+A, D — отсоединиться
```

### Вариант 3: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

```bash
docker build -t centr-krasok-bot .
docker run -e TELEGRAM_TOKEN=токен -e OPENROUTER_API_KEY=ключ centr-krasok-bot
```

---


# Что было сделано

1. **Сбор данных**: Анализ официального сайта centr-krasok.kz (главная страница, контакты, о компании)
2. **Структурирование**: Информация разбита по категориям (бренды, услуги, контакты, условия для дизайнеров)
3. **База знаний**: Подготовлен файл company_data.py с реальными данными (45 000 оттенков, 20+ брендов)
4. **Telegram-бот**: Реализован на python-telegram-bot с поддержкой чата, команд /start, /reset, /help
5. **AI-интеграция**: Подключён OpenRouter API (бесплатно, без региональных блокировок) с системным промптом
6. **Контекст**: История диалога (последние 10 сообщений на пользователя)
7. **Защита от спама**: Rate limiting (2 секунды между запросами)
8. **UX**: Индикатор печати, приветствие, /help с примерами, сброс контекста

## Docker (правильная команда)

```bash
docker build -t centr-krasok-bot .
docker run -e TELEGRAM_TOKEN=токен -e OPENROUTER_API_KEY=ключ centr-krasok-bot

## 🔗 Ссылка на проект

**GitHub:** [github.com/akzholbek05-sketch/centr-krasok-telegram-bot](http
s://github.com/akzholbek05-sketch/centr-krasok-telegram-bot)
