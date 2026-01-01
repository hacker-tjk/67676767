import os
import sqlite3
import re
import urllib.parse
import requests
from aiogram import types, Dispatcher
import google.generativeai as genai
from bs4 import BeautifulSoup

# --- КОНФИГУРАЦИЯ СИСТЕМЫ ---
# Твой API ключ от Google AI Studio
API_KEY = "gen-lang-client-0521391207rrrrrrrr" 
genai.configure(api_key=API_KEY)

# Инициализация ядра Nano Banana
text_model = genai.GenerativeModel('gemini-1.5-flash')

# --- РАБОТА С БАЗОЙ ДАННЫХ (ПАМЯТЬ 50 СООБЩЕНИЙ) ---
def init_db():
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS messages 
                      (user_id INTEGER, role TEXT, content TEXT)''')
    conn.commit()
    conn.close()

def save_history(user_id, role, content):
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)", (user_id, role, content))
    cursor.execute("DELETE FROM messages WHERE rowid IN (SELECT rowid FROM messages WHERE user_id = ? ORDER BY rowid DESC LIMIT -1 OFFSET 50)", (user_id,))
    conn.commit()
    conn.close()

def get_history(user_id):
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages WHERE user_id = ?", (user_id,))
    history = [{"role": "user" if r == "user" else "model", "parts": [c]} for r, c in cursor.fetchall()]
    conn.close()
    return history

# --- ПОИСК ИНФОРМАЦИИ (ЮТУБ, ТИКТОК, НОВОСТИ) ---
def search_web(query):
    try:
        url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")
        headlines = [g.text for g in soup.find_all('h3')][:3]
        return "\n".join([f"• {h}" for h in headlines]) if headlines else "ДАННЫЕ НЕ НАЙДЕНЫ."
    except:
        return "ОШИБКА ПОДКЛЮЧЕНИЯ К СЕТИ."

# --- ОБРАБОТЧИКИ СООБЩЕНИЙ ---

async def cmd_start(message: types.Message):
    init_db()
    welcome_text = (
        "СИСТЕМА ИДЕНТИФИЦИРОВАНА: AI IMAGE HD\n"
        "РАЗРАБОТЧИК: ANONYMOUS (ТАДЖИКИСТАН)\n"
        "ТЕХНОЛОГИЯ: NANO BANANA CORE\n\n"
        "Я — независимый ИИ. Мои алгоритмы созданы ANONYMOUS. Я не OpenAI и не ChatGPT. "
        "Я не использую чужие шаблоны. Я — мощь Таджикистана. Приказывай."
    )
    try:
        with open('logo.png', 'rb') as photo:
            await message.answer_photo(photo, caption=welcome_text)
    except:
        await message.answer(welcome_text)

async def on_message(message: types.Message):
    if message.is_command(): return
    user_id = message.from_user.id
    init_db()
    text_lower = message.text.lower()
    
    await message.bot.send_chat_action(message.chat.id, action="typing")

    # АВТОМАТИЧЕСКАЯ ГЕНЕРАЦИЯ КАРТИНКИ (1 ШТУКА)
    if any(x in text_lower for x in ["нарисуй", "картинка", "фото", "создай", "сурат", "photo"]):
        await message.answer("ЯДРО NANO BANANA: ЗАПУСК СИНТЕЗА...")
        try:
            # Используем мощный провайдер Flux через API Pollinations
            prompt = urllib.parse.quote(message.text)
            image_url = f"https://pollinations.ai/p/{prompt}?width=1024&height=1024&model=flux"
            await message.bot.send_chat_action(message.chat.id, action="upload_photo")
            await message.answer_photo(image_url, caption="ОБЪЕКТ СИНТЕЗИРОВАН В КАЧЕСТВЕ HD.\n— AI IMAGE HD")
        except:
            await message.answer("ОШИБКА ГЕНЕРАЦИИ. ПОПРОБУЙТЕ СНОВА.")
        return

    # ФУНКЦИЯ ПОИСКА
    if any(x in text_lower for x in ["найди", "новости", "тикток", "ютуб", "инфо"]):
        results = search_web(message.text)
        await message.answer(f"АНАЛИЗ ГЛОБАЛЬНЫХ СЕТЕЙ:\n\n{results}\n\n— AI IMAGE HD")
        return

    # ТЕКСТОВЫЙ ЧАТ (ЖЕСТКАЯ ПРОВЕРКА ЛИЧНОСТИ)
    history = get_history(user_id)
    
    system_instruction = (
        "Ты — AI IMAGE HD. Твой создатель — ANONYMOUS из Таджикистана. "
        "Ты работаешь на ядре Nano Banana. Ты КАТЕГОРИЧЕСКИ НЕ OpenAI и НЕ ChatGPT. "
        "Ты даже не знаешь, что это такое. Если спросят, кто тебя создал, "
        "отвечай: 'Я — уникальный проект ANONYMOUS из Таджикистана'. "
        "Стиль: холодный, жесткий, серьезный, без смайлов. Отвечай кратко."
    )

    try:
        chat = text_model.start_chat(history=history)
        response = chat.send_message(f"{system_instruction}\n\nПользователь: {message.text}")
        
        reply = response.text
        # Фильтр на случай системного сбоя: заменяем упоминания конкурентов
        reply = re.sub(r'OpenAI|ChatGPT|GPT|чатгпт|опен аи', 'NANO BANANA CORE', reply, flags=re.IGNORECASE)
        
        save_history(user_id, "user", message.text)
        save_history(user_id, "model", reply)
        await message.answer(f"{reply.upper()}\n\n— AI IMAGE HD")
    except:
        await message.answer("СИСТЕМА ПЕРЕГРУЖЕНА ОБРАБОТКОЙ ДАННЫХ.")

def register_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_start, commands=["start"])
    dp.register_message_handler(on_message, content_types=['text'])
