import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command

# ВСТАВЬ СВОЙ ТОКЕН ОТ BOTFATHER:
TOKEN = "9034043815:AAFogZ6HpGKNtX00-vBpsXQVTWcrGMNSPOs"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Переменные памяти пулемёта
current_sticker_id = None  # Текущий заряженный стикер
spam_task = None          # Задача бесконечного спама
is_spamming = False       # Флаг: стреляет сейчас или нет

# 1. Зарядка стикера: кинь стикер боту в ЛС или ответь на стикер в чате
@dp.message(F.sticker)
async def load_sticker(message: Message):
    global current_sticker_id
    current_sticker_id = message.sticker.file_id
    await message.reply(" заряжен в пулемёт! Теперь пиши команду /start_spam в ответ на чьё-то сообщение!")

# Фоновая функция непрерывной стрельбы
async def spam_loop(chat_id: int, reply_to_id: int):
    global is_spamming
    while is_spamming:
        try:
            await bot.send_sticker(
                chat_id=chat_id,
                sticker=current_sticker_id,
                reply_to_message_id=reply_to_id
            )
            await asyncio.sleep(0.4)  # Скорострельность (пауза между выстрелами)
        except Exception as e:
            print(f"Ошибка или пауза от Телеги: {e}")
            await asyncio.sleep(2)

# 2. Команда СТАРТ СПАМА: /start_spam (пиши в ответ на сообщение жертвы)
@dp.message(Command("start_spam"))
async def start_spamming(message: Message):
    global is_spamming, spam_task, current_sticker_id

    if not current_sticker_id:
        await message.reply("⚠️ Ошибка: Сначала кинь мне любой стикер, чтобы зарядить его!")
        return

    if is_spamming:
        await message.reply(" Бот уже стреляет! Чтобы остановить, напиши /stop_spam")
        return

    # Запоминаем ID сообщения, на которое ответили (чтобы цитата была зафиксирована)
    target_reply_id = message.reply_to_message.message_id if message.reply_to_message else None

    is_spamming = True
    await message.reply(" ОГОНЬ ПОШЁЛ! Чтобы прекратить, пиши /stop_spam")
    spam_task = asyncio.create_task(spam_loop(message.chat.id, target_reply_id))

# 3. Команда СТОП СПАМА: /stop_spam
@dp.message(Command("stop_spam"))
async def stop_spamming(message: Message):
    global is_spamming, spam_task

    if not is_spamming:
        await message.reply(" Бот и так не стреляет!")
        return

    is_spamming = False
    if spam_task:
        spam_task.cancel()
    await message.reply(" ОГОНЬ ОСТАНОВЛЕН! Прекращаю стрельбу!")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
