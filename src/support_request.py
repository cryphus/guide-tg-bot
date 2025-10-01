# src/support_request.py
import os
from telebot import types
import dotenv
from src.strings import MENU_TEXTS  # набор текстов главного меню для игнора
from src.buttons import support_menu

dotenv.load_dotenv()
SUPPORT_CHAT_ID = int(os.getenv("SUPPORT_CHAT_ID", "0"))  # чат куда прилетят заявки

# user_id -> состояние: текущий шаг + собранные данные
SUPPORT_STATE: dict[int, dict] = {}

def _reset(uid: int):
    SUPPORT_STATE[uid] = {
        "step": "phone",       # phone -> what -> actions -> expect -> name -> done
        "data": {
            "phone": "",
            "what": "",
            "actions": "",
            "expect": "",
            "name": "",
            "username": "",
        },
        "last_msg": None,
    }

def _format_ticket_text(uid: int, data: dict) -> str:
    username = data.get("username") or "-"
    return (
        "Новая заявка в поддержку\n"
        f"От: @{username} (id={uid})\n\n"
        f"1) Телефон: {data.get('phone','-')}\n\n"
        "2) Описание проблемы:\n"
        f"   • Что не работает: {data.get('what','-')}\n"
        f"   • Что пробовали: {data.get('actions','-')}\n"
        f"   • Ожидаемый результат: {data.get('expect','-')}\n\n"
        f"3) Имя/как обращаться: {data.get('name','-')}\n"
    )

def contact_kb() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(types.KeyboardButton(text="📲 Поделиться телефоном", request_contact=True))
    kb.add(types.KeyboardButton(text="Пропустить"))
    return kb

def register_handlers(bot):
    """Подключаем пошаговый мастер заявки"""

    # Точка входа (по inline-кнопке 'order_call')
    @bot.callback_query_handler(func=lambda call: call.data == 'order_call')
    def start_support_wizard(call: types.CallbackQuery):
        uid = call.from_user.id
        _reset(uid)
        SUPPORT_STATE[uid]["data"]["username"] = call.from_user.username or ""
        bot.send_message(
            uid,
            "Для оперативного решения вашего вопроса укажите номер телефона.\n"
            "Пожалуйста, нажмите кнопку ниже или пропустите шаг:",
            reply_markup=contact_kb()
        )
        bot.answer_callback_query(call.id)

    # ШАГ 1 — телефон (только контакт)
    @bot.message_handler(
        content_types=['contact'],
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "phone"
    )
    def collect_phone_contact(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE.get(uid)
        if not st or not m.contact:
            return

        # Если контакт чужой — просим отправить свой
        if m.contact.user_id and m.contact.user_id != uid:
            bot.send_message(uid, "Пожалуйста, отправьте ваш собственный номер через кнопку ниже.", reply_markup=contact_kb())
            return

        phone = m.contact.phone_number or ""
        st["data"]["phone"] = phone
        st["step"] = "what"

        # Уберём временную клавиатуру и перейдём к следующему шагу
        bot.send_message(
            uid,
            f"Номер получен: {phone}\n\nКратко опишите проблему: что именно не работает или не получается?",
            reply_markup=types.ReplyKeyboardRemove()
        )

    # Кнопка «Пропустить» — пропускаем номер и идём дальше
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "phone"
                       and (m.text == "Пропустить")
    )
    def skip_phone(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE.get(uid)
        if not st:
            return
        st["data"]["phone"] = ""  # явно пусто
        st["step"] = "what"
        bot.send_message(
            uid,
            "Окей, пропускаем телефон.\nКратко опишите проблему: что именно не работает или не получается?",
            reply_markup=support_menu()
        )


    # Если на шаге phone пришло что-то иное (не контакт и не Пропустить) — мягко просим нажать кнопку
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "phone"
                       and not (m.text and m.text.strip() in MENU_TEXTS)
                       and m.content_type != 'contact'
                       and m.text != "Пропустить"
                       and m.text != "/menu"
    )
    def phone_requires_contact(m: types.Message):
        uid = m.from_user.id
        bot.send_message(
            uid,
            "Чтобы продолжить, нажмите «📲 Поделиться телефоном» ниже\nили «Пропустить», чтобы оставить номер позже.",
            reply_markup=contact_kb()
        )

    # ШАГ 2 — что не работает
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "what"
                       and (m.text not in MENU_TEXTS)
    )
    def collect_what(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE[uid]
        st["data"]["what"] = (m.text or "").strip()
        st["step"] = "actions"
        bot.send_message(uid, "Какие действия вы уже предпринимали для решения?")

    # ШАГ 3 — какие действия предпринимали
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "actions"
                       and (m.text not in MENU_TEXTS)
    )
    def collect_actions(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE[uid]
        st["data"]["actions"] = (m.text or "").strip()
        st["step"] = "expect"
        bot.send_message(uid, "Какой результат вы ожидали?")

    # ШАГ 4 — ожидаемый результат
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "expect"
                       and (m.text not in MENU_TEXTS)
    )
    def collect_expect(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE[uid]
        st["data"]["expect"] = (m.text or "").strip()
        st["step"] = "name"
        bot.send_message(uid, "Как к вам можно обращаться?")

    # ШАГ 5 — имя, завершение
    @bot.message_handler(
        func=lambda m: SUPPORT_STATE.get(m.from_user.id, {}).get("step") == "name"
                       and not (m.text and m.text.strip() in MENU_TEXTS)
    )
    def collect_name_and_finish(m: types.Message):
        uid = m.from_user.id
        st = SUPPORT_STATE[uid]
        st["data"]["name"] = (m.text or "").strip()

        # Отправляем в чат поддержки
        ticket_text = _format_ticket_text(uid, st["data"])
        target = SUPPORT_CHAT_ID or uid  # если не задан — пошлём пользователю (для отладки)
        bot.send_message(target, ticket_text)

        # Подтверждение пользователю
        bot.send_message(
            uid,
            "Спасибо! Ваша заявка принята в работу. Наш специалист свяжется с вами по указанному номеру в течение 24 часов. Хорошего дня!"
        )

        # Очистка состояния
        SUPPORT_STATE.pop(uid, None)

def cancel_for_user(user_id: int) -> None:
    """Сбрасывает состояние мастера поддержки для пользователя, если было."""
    SUPPORT_STATE.pop(user_id, None)
