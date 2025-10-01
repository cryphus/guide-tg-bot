from re import S
import types
import telebot
from telebot import TeleBot, types
import dotenv
import os
import time

from src import buttons, strings, survey, support_request
from models import User, UserProduct
from services.activation import ActivationService
from schema import create_tables
from db import db
from src.strings import MENU_TEXTS

dotenv.load_dotenv()
token = os.getenv("TOKEN")
bot = TeleBot(token, parse_mode="Markdown")

MEDIA_GARBAGE: dict[int, list[int]] = {}  # chat_id -> [message_ids]

create_tables()

# Стек состояний по сообщению: {(chat_id, message_id): [ {"text":..., "markup":...}, ... ]}
history: dict[tuple[int, int], list[dict]] = {}

bot.set_my_commands([
    types.BotCommand("menu",  "Показать главное меню"),
])

@bot.message_handler(commands=["menu"])
def menu(message: telebot.types.Message):
    user_id = message.from_user.id
    markup = buttons.support_menu()
    bot.send_message(user_id, 'Выберите действие: ', reply_markup=markup)

survey.register_handlers(bot)
support_request.register_handlers(bot)

@bot.message_handler(commands=["start"])
def start(message: telebot.types.Message):
    user_id = message.from_user.id

    # разберём аргумент после /start
    # message.text может быть "/start", или "/start <b64>"
    parts = message.text.split(sep=' ',maxsplit=1)

    # если аргумента нет — просто приветствуем
    if len(parts) == 1:
        bot.send_message(user_id, strings.welcome_not_access)
        return

    # иначе пробуем активировать устройство из base64
    b64_arg = parts[1]

    res = ActivationService.activate_from_b64(
        tg_id=user_id,
        b64_code=b64_arg,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        make_active_always=True  # оставляем как хотел
    )

    if not res.get("ok"):
        bot.send_message(user_id, f"❌ Не получилось активировать устройство. Некорректный код активации.")
        return

    # успешная активация
    title = res["product_title"]
    total = res["total_user_products"]

    bot.send_message(user_id, f"✅ Устройство *{title}* успешно добавлено")

    if total <= 1:
        markup = buttons.support_menu()
        bot.send_message(user_id, 'Выберите действие: ', reply_markup=markup)
    else:
        u = User.get(user_id)
        if u:
            titles = u.get_device_titles()  # ['4G Камера', 'Сигнализация', ...]
            if titles:
                markup = buttons.list_devices(titles)
                bot.send_message(user_id, f'На данный момент у вас подключено {total} устройств, выберите активное:', reply_markup=markup)
    



@bot.callback_query_handler(func=lambda call: call.data.startswith('device-'))
def handle_device_selection(call: telebot.types.CallbackQuery):
    """Выбор устройства по НАЗВАНИЮ из callback_data 'device-<title>'"""
    user_id = call.from_user.id
    device_title = call.data.split('device-', 1)[1].strip()

    # 1) найти продукт по title среди устройств пользователя
    with db() as conn:
        row = conn.execute("""
            SELECT p.id, p.title
            FROM user_products up
            JOIN products p ON p.id = up.product_id
            WHERE up.user_id = ? AND p.title = ?
            ORDER BY up.activated_at DESC
            LIMIT 1
        """, (user_id, device_title)).fetchone()

    if not row:
        bot.answer_callback_query(call.id, "Устройство не найдено среди ваших.")
        return

    product_id = row["id"]
    title = row["title"]

    # 2) проверить владение (на всякий)
    if not UserProduct.owns(user_id, product_id):
        bot.answer_callback_query(call.id, "Это устройство не привязано к вашему аккаунту.")
        return

    # 3) сделать активным
    u = User.get(user_id)
    if not u:
        bot.answer_callback_query(call.id, "Пользователь не найден.")
        return

    if u.set_active_product(product_id):
        bot.answer_callback_query(call.id, "Активное устройство обновлено.")
        bot.send_message(
            user_id,
            f"✅ Активное устройство изменено на: *{title}*"
        )
        # показать меню поддержки
        markup = buttons.support_menu()
        bot.send_message(user_id, "Выберите действие:", reply_markup=markup)
    else:
        bot.answer_callback_query(call.id, "Не удалось изменить активное устройство.")


@bot.message_handler(content_types=['text'])
def handle_text(message: telebot.types.Message):
    user_id = message.chat.id
    text = message.text

    if text in MENU_TEXTS:
        survey.cancel_for_user(user_id)
        support_request.cancel_for_user(user_id)


    if text == '📖 Инструкция и подключение':
        bot.send_message(user_id, 
        'Выберите интересующий Вас раздел:', 
        reply_markup=buttons.guide_menu())
    elif text == '⚙️ Настройки и функции':
        bot.send_message(user_id, 
        'Выберите интересующий Вас раздел:', 
        reply_markup=buttons.settings_menu())
    elif text == '❓ Решение проблем':
        bot.send_message(user_id, 
        'Выберите интересующий Вас раздел:', 
        reply_markup=buttons.faq_menu())
    elif text == '💡 Полезные советы':
        bot.send_message(user_id, 
        'Выберите интересующий Вас раздел:', 
        reply_markup=buttons.tips_menu())
    elif text == '🤝 Помогите нам стать лучше!':
        msg = '''Приветствуем! Мы — небольшая развивающаяся команда. Нам очень важна обратная связь от реальных пользователей, чтобы делать устройства именно под Ваши задачи.
Помогите нам стать лучше! Заполните короткую анкету (это займет 2-3 минуты) и повлияйте на развитие продукта напрямую. Заранее спасибо за Ваше время и участие! 🙏
Принять участие?
'''
        bot.send_message(
        message.chat.id,
        msg,
        reply_markup=buttons.yes_no_menu()  # <- твоя функция из buttons.py
    )
    elif text == "📞 Поддержка":
        msg = '''Прежде всего, проверьте, пожалуйста, раздел «Решение проблем» — там есть ответы на большинство вопросов!

Если Вашей проблемы нет, Вы можете:
•   💬 *Написать в чат поддержки на Wildberries [ССЫЛКА]*
•   📞 *Заказать обратную связь (опишите проблему и оставьте свои контакты, мы свяжемся с Вами в течение 24 часов) [ФОРМА]*
'''
        markup = types.InlineKeyboardMarkup()
        markup.add(buttons.order_call)
        markup.add(buttons.main_menu)
        bot.send_message(user_id, msg, reply_markup=markup)
        
    
    elif text == '◀️ Сменить устройство':
        u = User.get(user_id)
        if u:
            titles = u.get_device_titles()  # ['4G Камера', 'Сигнализация', ...]
            if titles:
                markup = buttons.list_devices(titles)
                bot.send_message(user_id, f'Выберите активное устройство:', reply_markup=markup)

    else:
        bot.send_message(user_id, 
        'Извините, я не понимаю команду. Пожалуйста, выберите нужный пункт из меню ниже.'
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith('guide-'))
def handle_guide(call: telebot.types.CallbackQuery):
    chat_id = call.message.chat.id

    # 0) Снести старые картинки, если были
    cleanup_media_group(bot, chat_id)

    # 1) Сохраняем состояние исходного сообщения (если нужно)
    push_state(call.message)

    # 2) Текст
    data = call.data
    if data == 'guide-connect_video':
        msg_text = 'Здесь должно быть видео'
        images = []  # нет картинок
    elif data == 'guide-connect_text':
        msg_text = strings.connect_text
        images = ["guide-connect_text1"]
    elif data == 'guide-check_indikator':
        msg_text = strings.check_indikator
        images = []
    elif data == 'guide-select_sim':
        msg_text = strings.select_sim
        images = []
    elif data == 'guide-scan_qr':
        msg_text = strings.scan_qr
        images = []
    else:
        msg_text = 'Ошибка обработки call.data'
        images = []

    # 3) Кнопки (Назад)
    kb = types.InlineKeyboardMarkup()
    kb.add(buttons.back)

    # 4) Если есть картинки — отправляем альбомом и запоминаем id
    if images:
        msgs = send_images_group(
            bot,
            chat_id,
            image_names=images,
            base_path="src/images",
            caption=None  # или msg_text, если нужна подпись на первой картинке
        )
        remember_media_group(chat_id, msgs)
    
    # 5) Редактируем старое сообщение текстом
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=call.message.message_id,
        text=msg_text,
        reply_markup=kb
    )

    
    

    bot.answer_callback_query(call.id)



@bot.callback_query_handler(func=lambda c: c.data.startswith("settings-"))
def on_settings(c: telebot.types.CallbackQuery):
    # сохраним текущее состояние, чтобы "Назад" вернуло и текст, и кнопки
    push_state(c.message)

    text = strings.SETTINGS_TEXTS.get(c.data, "Раздел в разработке.")

    # клавиатура с кнопкой Назад (buttons.back = InlineKeyboardButton(callback_data='back'))
    kb = types.InlineKeyboardMarkup()
    kb.add(buttons.back)

    bot.edit_message_text(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        text=text,
        reply_markup=kb
    )
    bot.answer_callback_query(c.id)


@bot.callback_query_handler(func=lambda c: c.data.startswith("faq-"))
def on_faq(c: telebot.types.CallbackQuery):
    # сохранить предыдущее состояние сообщения
    push_state(c.message)

    text = strings.FAQ_TEXTS.get(c.data, "Раздел в разработке.")
    kb = types.InlineKeyboardMarkup()
    kb.add(buttons.back)

    bot.edit_message_text(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        text=text,
        reply_markup=kb
    )
    bot.answer_callback_query(c.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("tips-"))
def on_tips(c: telebot.types.CallbackQuery):
    # если используешь стек — сохраним предыдущее состояние
    push_state(c.message)

    text = strings.TIPS_TEXTS.get(c.data, "Раздел в разработке.")
    kb = types.InlineKeyboardMarkup()
    kb.add(buttons.back)

    bot.edit_message_text(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        text=text,
        reply_markup=kb
    )
    bot.answer_callback_query(c.id)
        
    
@bot.callback_query_handler(func=lambda call: call.data == 'back')
def handle_back(call: telebot.types.CallbackQuery):
    cleanup_media_group(bot, call.message.chat.id)
    prev = pop_state(call.message)
    if not prev:
        bot.answer_callback_query(call.id, "Нет сохранённого состояния")
        return

    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=prev["text"],
        reply_markup=prev["markup"]   # может быть None — это ок
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'main_menu')
def handle_back(call: telebot.types.CallbackQuery):
    print(call)
    markup = buttons.support_menu()
    bot.send_message(call.from_user.id, "Возврат в главное меню", reply_markup=markup)
    bot.answer_callback_query(call.id)

@bot.message_handler(content_types=['sticker'])
def sticker_handler(message: telebot.types.Message):
    bot.send_message(message.chat.id, "Извините, я не понимаю команду. Пожалуйста, выберите нужный пункт из меню ниже.")






def push_state(msg: types.Message):
    key = (msg.chat.id, msg.message_id)
    state = {
        "text": msg.text or "",
        "markup": msg.reply_markup  # InlineKeyboardMarkup (может быть None)
    }
    history.setdefault(key, []).append(state)

def pop_state(msg: types.Message):
    key = (msg.chat.id, msg.message_id)
    stack = history.get(key)
    if stack:
        prev = stack.pop()
        if not stack:
            history.pop(key, None)  # очищаем пустые
        return prev
    return None

def send_images_group(bot, chat_id: int, image_names: list[str], base_path="src/images", caption: str = None) -> list:
    """
    Отправляет .jpg картинки одной группой.
    Возвращает список Message, который вернул send_media_group.
    """
    media = []
    for idx, name in enumerate(image_names):
        if not name.lower().endswith(".jpg"):
            name = f"{name}.jpg"
        path = os.path.join(base_path, name)
        if not os.path.exists(path):
            bot.send_message(chat_id, f"⚠️ Изображение {name} не найдено.")
            continue

        with open(path, "rb") as f:
            data = f.read()
        if idx == 0 and caption:
            media.append(types.InputMediaPhoto(data, caption=caption))
        else:
            media.append(types.InputMediaPhoto(data))

    if not media:
        return []
    # Важно: send_media_group возвращает список Message
    return bot.send_media_group(chat_id, media)

def remember_media_group(chat_id: int, messages: list) -> None:
    """
    Сохраняем id сообщений (ответ send_media_group возвращает список Message).
    """
    ids = [m.message_id for m in messages if hasattr(m, "message_id")]
    if not ids:
        return
    # Если были старые — добавим к списку (опционально можно заменять)
    prev = MEDIA_GARBAGE.get(chat_id, [])
    MEDIA_GARBAGE[chat_id] = prev + ids

def cleanup_media_group(bot, chat_id: int) -> None:
    """
    Удаляем все сохранённые сообщения медиагруппы в этом чате.
    Удалять можно только сообщения, отправленные ботом.
    """
    ids = MEDIA_GARBAGE.pop(chat_id, [])
    for mid in ids:
        try:
            bot.delete_message(chat_id, mid)
        except Exception:
            # молча игнорируем, если удалять нельзя/уже удалено
            pass

bot.infinity_polling(skip_pending=True)



