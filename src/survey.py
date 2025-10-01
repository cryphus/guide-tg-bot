import os
from telebot import types
import dotenv
from src import buttons # чтобы использовать back-кнопку и т.п.
from src.strings import MENU_TEXTS


dotenv.load_dotenv()
REPORT_CHAT_ID = int(os.getenv("REPORT_CHAT_ID", "0"))


def _is_menu_text(m: types.Message) -> bool:
    return bool(m.text) and m.text.strip() in MENU_TEXTS

# user_id -> состояние опроса
SURVEY_STATE: dict[int, dict] = {}

def _survey_reset(user_id: int):
    SURVEY_STATE[user_id] = {
        "step": "q1",
        "answers": {},
        "q3": set(),    # выбранные пункты жизненной ситуации (callback ключи)
        "q4": set(),    # выбранные пункты целей использования (callback ключи)
        "last_msg": None,  # message_id последнего редактируемого сообщения
    }

# Подписи (label-словарики) для сохранения красивых значений
Q1_AGE_LABELS = {
    "q1_l25": "До 25 лет",
    "q1_l2534": "25-34 года",
    "q1_l3544": "35-44 года",
    "q1_l4554": "45-54 года",
    "q1_l55": "55 лет и старше",
}

Q2_SEX_LABELS = {
    "q2_man": "Мужской",
    "q2_woman": "Женский",
}

Q3_LABELS = {
    "q3_alone": "Живу один/одна",
    "q3_spouse": "Супруг(а)",
    "q3_children": "Дети",
    "q3_parents": "Родители или другие родственники",
    "q3_pets": "Домашние животные",
}

Q4_LABELS = {
    "q4_home": "Безопасность дома/дачи",
    "q4_apartment": "Наблюдение за квартирой",
    "q4_car": "Наблюдение за автомобилем",
    "q4_pets": "Наблюдение за питомцами",
    "q4_children": "Наблюдение за детьми",
    "q4_nanny": "Контроль няни/уборщицы",
    "q4_staff": "Контроль персонала",
    "q4_other": "Другое",
}

# ==== ДИНАМИЧЕСКИЕ КЛАВИАТУРЫ (для галочек) ====

def kb_q1_age() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton('До 25 лет', callback_data='q1_l25'),
        types.InlineKeyboardButton('25-34 года', callback_data='q1_l2534'),
    )
    kb.add(
        types.InlineKeyboardButton('35-44 года', callback_data='q1_l3544'),
        types.InlineKeyboardButton('45-54 года', callback_data='q1_l4554'),
    )
    kb.add(types.InlineKeyboardButton('55 лет и старше', callback_data='q1_l55'))
    return kb

def kb_q2_sex() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton('Мужской', callback_data='q2_man'),
        types.InlineKeyboardButton('Женский', callback_data='q2_woman'),
    )
    return kb

def kb_q3_situation(user_id: int) -> types.InlineKeyboardMarkup:
    selected = SURVEY_STATE[user_id]["q3"]
    def mark(cb): return f"✅ {Q3_LABELS[cb]}" if cb in selected else Q3_LABELS[cb]

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(mark('q3_alone'), callback_data='q3_alone'))
    kb.add(types.InlineKeyboardButton(mark('q3_spouse'), callback_data='q3_spouse'))
    kb.add(types.InlineKeyboardButton(mark('q3_children'), callback_data='q3_children'))
    kb.add(types.InlineKeyboardButton(mark('q3_parents'), callback_data='q3_parents'))
    kb.add(types.InlineKeyboardButton(mark('q3_pets'), callback_data='q3_pets'))
    kb.add(types.InlineKeyboardButton('Далее ➡️', callback_data='q3_next'))
    return kb

def kb_q4_purpose(user_id: int) -> types.InlineKeyboardMarkup:
    selected = SURVEY_STATE[user_id]["q4"]
    def mark(cb): return f"✅ {Q4_LABELS[cb]}" if cb in selected else Q4_LABELS[cb]

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(mark('q4_home'), callback_data='q4_home'))
    kb.add(types.InlineKeyboardButton(mark('q4_apartment'), callback_data='q4_apartment'))
    kb.add(types.InlineKeyboardButton(mark('q4_car'), callback_data='q4_car'))
    kb.add(types.InlineKeyboardButton(mark('q4_pets'), callback_data='q4_pets'))
    kb.add(types.InlineKeyboardButton(mark('q4_children'), callback_data='q4_children'))
    kb.add(types.InlineKeyboardButton(mark('q4_nanny'), callback_data='q4_nanny'))
    kb.add(types.InlineKeyboardButton(mark('q4_staff'), callback_data='q4_staff'))
    kb.add(types.InlineKeyboardButton(mark('q4_other'), callback_data='q4_other'))
    kb.add(types.InlineKeyboardButton('Готово ✅', callback_data='q4_next'))
    return kb

# ==== ХЭНДЛЕРЫ (их надо импортировать/подключить в main.py) ====

def register_handlers(bot):

    @bot.callback_query_handler(func=lambda c: c.data == 'yes')
    def survey_start(c):
        user_id = c.from_user.id
        _survey_reset(user_id)
        m = bot.send_message(user_id, "Укажите, пожалуйста, Ваш возраст:", reply_markup=kb_q1_age())
        SURVEY_STATE[user_id]["last_msg"] = m.message_id
        bot.answer_callback_query(c.id)

    @bot.callback_query_handler(func=lambda c: c.data == 'no')
    def survey_later(c):
        bot.answer_callback_query(c.id, "Окей, напомню позже 👍")

    # ВОПРОС 1 — возраст
    @bot.callback_query_handler(func=lambda c: c.data.startswith('q1_'))
    def survey_q1(c):
        uid = c.from_user.id
        st = SURVEY_STATE.get(uid)
        if not st or st["step"] != "q1":
            bot.answer_callback_query(c.id); return

        st["answers"]["age"] = Q1_AGE_LABELS.get(c.data, "-")
        st["step"] = "q2"

        bot.edit_message_text(
            chat_id=c.message.chat.id,
            message_id=st["last_msg"],
            text="Укажите, пожалуйста, Ваш пол:",
            reply_markup=kb_q2_sex()
        )
        bot.answer_callback_query(c.id)

    # ВОПРОС 2 — пол
    @bot.callback_query_handler(func=lambda c: c.data.startswith('q2_'))
    def survey_q2(c):
        uid = c.from_user.id
        st = SURVEY_STATE.get(uid)
        if not st or st["step"] != "q2":
            bot.answer_callback_query(c.id); return

        st["answers"]["sex"] = Q2_SEX_LABELS.get(c.data, "-")
        st["step"] = "q3"

        bot.edit_message_text(
            chat_id=c.message.chat.id,
            message_id=st["last_msg"],
            text="Какая у Вас жизненная ситуация? (Можно выбрать несколько вариантов)",
            reply_markup=kb_q3_situation(uid)
        )
        bot.answer_callback_query(c.id)

    # ВОПРОС 3 — жизненная ситуация (мультивыбор)
    # ВОПРОС 3 — жизненная ситуация (мультивыбор)
    @bot.callback_query_handler(func=lambda c: c.data.startswith('q3_'))
    def survey_q3(c):
        uid = c.from_user.id
        st = SURVEY_STATE.get(uid)
        if not st or st["step"] != "q3":
            bot.answer_callback_query(c.id); return

        if c.data == "q3_next":
            # ✅ валидация: должен быть выбран хотя бы один пункт
            if not st["q3"]:
                bot.answer_callback_query(
                    c.id,
                    "Пожалуйста, выберите хотя бы один вариант перед продолжением.",
                    show_alert=True
                )
                return

            st["answers"]["situation"] = [Q3_LABELS[k] for k in st["q3"]]
            st["step"] = "q4"
            bot.edit_message_text(
                chat_id=c.message.chat.id,
                message_id=st["last_msg"],
                text="Для чего Вы в основном используете камеру? (Можно выбрать несколько вариантов)",
                reply_markup=kb_q4_purpose(uid)
            )
            bot.answer_callback_query(c.id)
            return

        key = c.data
        sel = st["q3"]
        sel.remove(key) if key in sel else sel.add(key)

        bot.edit_message_reply_markup(
            chat_id=c.message.chat.id,
            message_id=st["last_msg"],
            reply_markup=kb_q3_situation(uid)
        )
        bot.answer_callback_query(c.id)

    # ВОПРОС 4 — цели использования (мультивыбор)
    @bot.callback_query_handler(func=lambda c: c.data.startswith('q4_'))
    def survey_q4(c):
        uid = c.from_user.id
        st = SURVEY_STATE.get(uid)
        if not st or st["step"] != "q4":
            bot.answer_callback_query(c.id); return

        if c.data == "q4_next":
            # ✅ валидация: должен быть выбран хотя бы один пункт
            if not st["q4"]:
                bot.answer_callback_query(
                    c.id,
                    "Пожалуйста, выберите хотя бы один вариант перед продолжением.",
                    show_alert=True
                )
                return

            st["answers"]["purpose"] = [Q4_LABELS[k] for k in st["q4"]]
            st["step"] = "q5"
            bot.edit_message_text(
                chat_id=c.message.chat.id,
                message_id=st["last_msg"],
                text="Что для Вас самое главное в работе камеры?\nНапишите коротко в ответном сообщении."
            )
            bot.answer_callback_query(c.id)
            return

        key = c.data
        sel = st["q4"]
        sel.remove(key) if key in sel else sel.add(key)

        bot.edit_message_reply_markup(
            chat_id=c.message.chat.id,
            message_id=st["last_msg"],
            reply_markup=kb_q4_purpose(uid)
        )
        bot.answer_callback_query(c.id)

    # ВОПРОС 5 — открытый ответ
    @bot.message_handler(func=lambda m: SURVEY_STATE.get(m.from_user.id, {}).get("step") == "q5" and not (m.text and m.text.strip() in MENU_TEXTS))
    def survey_q5_text(m):
        uid = m.from_user.id
        st = SURVEY_STATE[uid]
        st["answers"]["important"] = (m.text or "").strip()
        st["step"] = "q6"
        bot.send_message(uid, "Были ли какие-то сложности с настройкой камеры? Что хотелось бы улучшить в руководстве?\nНапишите ответ:")

    # ВОПРОС 6 — открытый ответ + отчёт
    @bot.message_handler(func=lambda m: SURVEY_STATE.get(m.from_user.id, {}).get("step") == "q6" and not (m.text and m.text.strip() in MENU_TEXTS))
    def survey_q6_text(m):
        uid = m.from_user.id
        st = SURVEY_STATE[uid]
        st["answers"]["setup_issues"] = (m.text or "").strip()

        _send_survey_report(bot, uid, st["answers"], m)
        bot.send_message(uid, "Спасибо! Ваши ответы сохранены 🙌")

        SURVEY_STATE.pop(uid, None)

def _send_survey_report(bot, user_id: int, answers: dict, ctx_message: types.Message):
    target_chat = REPORT_CHAT_ID or user_id

    situation = ", ".join(answers.get("situation") or []) or "—"
    purpose   = ", ".join(answers.get("purpose") or []) or "—"

    text = (
        f"Опрос от @{ctx_message.from_user.username or 'unknown'} (id={user_id})\n\n"
        f"Возраст: {answers.get('age', '—')}\n"
        f"Пол: {answers.get('sex', '—')}\n"
        f"Жизненная ситуация: {situation}\n"
        f"Использование камеры: {purpose}\n"
        f"Главное в работе камеры: {answers.get('important', '—')}\n"
        f"Сложности/пожелания по инструкции: {answers.get('setup_issues', '—')}\n"
    )
    bot.send_message(target_chat, text)



def cancel_for_user(user_id: int) -> None:
    """Сбрасывает состояние опроса для пользователя, если было."""
    SURVEY_STATE.pop(user_id, None)