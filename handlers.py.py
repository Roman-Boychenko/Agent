from aiogram.types import Message, BotCommand, CallbackQuery
from aiogram import Bot, Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton as IKB
from libs import answer_proxy_api
import logging
import os
from dotenv import load_dotenv
load_dotenv()


router = Router()
dict_memory = dict()  # Словарь для сохранения истории переписки


# Inline кнопка для очистки истории переписки
def kb_clear_memory():
    return InlineKeyboardMarkup(
        inline_keyboard=[[IKB(text="🗑️ Очистить память",
                              callback_data="clear_memory")]])


# Функция очистки истории переписки по id пользователя
async def clear_memory(tg_id):
    try:
        global dict_memory
        dict_memory[tg_id] = ''
        logging.info(f'Очистка истории переписки ({tg_id}) {dict_memory[tg_id]}')
    except:
        logging.error('clear_memory()')


# Обработка нажатия на кнопку - очистка истории переписки
@router.callback_query(F.data == "clear_memory")
async def handle_clear_callback(callback: CallbackQuery):
    await clear_memory(callback.from_user.id)
    await callback.message.delete()


# Меню бота
@router.startup()
async def set_menu_button(bot: Bot):
    main_menu_commands = [
        BotCommand(command='/start', description='Начать диалог'),
        BotCommand(command='/clear', description='Очистить историю')]
    await bot.set_my_commands(main_menu_commands)


# Обработка команды /start
@router.message(Command('start'))
async def cmd_start(message: Message):
    await clear_memory(message.from_user.id)
    await message.answer(
        "🍳 Здравствуй, повар, смело входи!\n"
        "О блюдах разных расскажи.\n"
        "Спроси рецепт, совет возьми —\n"
        "Отвечу рифмой, погляди!\n\n"
        "Вот что я умею:\n"
        "• Рецепты блюд любой кухни\n"
        "• Советы по готовке\n"
        "• Замена продуктов\n"
        "• Кулинарные хитрости\n\n"
        "/clear - очистить историю диалога"
    )


# Обработка команды /clear
@router.message(Command('clear'))
async def cmd_clear(message: Message):
    await clear_memory(message.from_user.id)
    await message.answer("🧹 История очищена! Начинаем новый разговор.")


# Обработка текстового сообщения от пользователя
@router.message(F.text)
async def handle_dialog(message: Message):
    logging.info(f"Запрос от {message.from_user.id}: {message.text}")
    
    global dict_memory
    if message.from_user.id not in dict_memory:
        dict_memory[message.from_user.id] = ''
    history = dict_memory.get(message.from_user.id, '')

    # Запрос к прокси API
    response = await answer_proxy_api(
        user_query=message.text,
        history=history
    )

    # Ограничение длины ответа (максимум 1500 символов)
    if len(response) > 1500:
        response = response[:1500] + "\n\n... (продолжение в следующем сообщении)"

    await message.answer(response)
    await message.answer(
        "❓ Задайте следующий вопрос или /clear для очистки истории",
        reply_markup=kb_clear_memory()
    )

    # Запись диалога в историю
    dict_memory[message.from_user.id] += f"\n\nПользователь: {message.text}\nБот: {response[:500]}..."
    logging.info(f"Ответ отправлен {message.from_user.id}")