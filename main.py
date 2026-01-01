from aiogram import Bot, Dispatcher, executor
from handlers import register_handlers

# ТОКЕН ТВОЕГО БОТА ИЗ @BotFather
TOKEN = "8505740315:AAHF0_gJXf8z_DRWN3TbOg3ofyoIShIJguA"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# Подключаем логику
register_handlers(dp)

if __name__ == '__main__':
    print("AI IMAGE HD: ЯДРО NANO BANANA ЗАПУЩЕНО")
    print("РАЗРАБОТЧИК: ANONYMOUS (ТАДЖИКИСТАН)")
    executor.start_polling(dp, skip_updates=True)