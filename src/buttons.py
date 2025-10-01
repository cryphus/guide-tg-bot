from ast import arg
from logging import Manager
from telebot import types
from src.strings import MENU_TEXTS


# ГЛАВНОЕ МЕНЮ
guide = types.KeyboardButton(text=MENU_TEXTS[0])
settings = types.KeyboardButton(text=MENU_TEXTS[1])
problems = types.KeyboardButton(text=MENU_TEXTS[2])
support = types.KeyboardButton(text=MENU_TEXTS[3])
useful_tips = types.KeyboardButton(text=MENU_TEXTS[4])
help_us = types.KeyboardButton(text=MENU_TEXTS[5])
change_device = types.KeyboardButton(text=MENU_TEXTS[6])

def support_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(guide, settings)
    markup.add(problems, useful_tips)
    markup.add(support, help_us,change_device)

    return markup

# СИСТЕМНЫЕ КНОПКИ
back = types.InlineKeyboardButton(text='◀️ Назад', callback_data='back')
main_menu = types.InlineKeyboardButton(text = '🏠 В главное меню', callback_data='main_menu')

def list_devices(list_device:list):
    markup = types.InlineKeyboardMarkup()
    for device in list_device:
        markup.add(types.InlineKeyboardButton(text=device, callback_data=f'device-{device}'))
    return markup

# ИНСТРУКЦИЯ И ПОДКЛЮЧЕНИЕ
guide_connect_video = types.InlineKeyboardButton(text='🎬 Подключение и функционал (видео)', callback_data='guide-connect_video')
guide_connect_text = types.InlineKeyboardButton(text='📝 Подключение и функционал (текст)', callback_data='guide-connect_text')
guide_check_indikator = types.InlineKeyboardButton(text='🔦 Важно: Как понять индикаторы?', callback_data='guide-check_indikator')
guide_select_sim = types.InlineKeyboardButton(text='📶 Какая SIM-карта подойдет?', callback_data='guide-select_sim')
guide_scan_qr = types.InlineKeyboardButton(text='📱 Как отсканировать QR-код?', callback_data='guide-scan_qr')

def guide_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(guide_connect_video)
    markup.add(guide_connect_text)
    markup.add(guide_check_indikator)
    markup.add(guide_select_sim)
    markup.add(guide_scan_qr)
    return markup


# НАСТРОЙКИ И ФУНКЦИИ
settings_notifications = types.InlineKeyboardButton(
    text="🔔 Быть в курсе передвижений",
    callback_data="settings-notifications"
)
settings_zone = types.InlineKeyboardButton(
    text="🎯 Выделить зону слежения",
    callback_data="settings-zone"
)
settings_talk = types.InlineKeyboardButton(
    text="🗣️ Говорить через камеру",
    callback_data="settings-talk"
)
settings_power_modes = types.InlineKeyboardButton(
    text="🔋 Режимы работы: Какой выбрать?",
    callback_data="settings-power_modes"
)
settings_night_vision = types.InlineKeyboardButton(
    text="🌙 Отключить ночную подсветку",
    callback_data="settings-night_vision"
)
settings_led = types.InlineKeyboardButton(
    text="💡 Отключить световой индикатор записи",
    callback_data="settings-led"
)
settings_flip = types.InlineKeyboardButton(
    text="📱 Перевернуть изображение",
    callback_data="settings-flip"
)
settings_siren = types.InlineKeyboardButton(
    text="🚨 Включить сирену",
    callback_data="settings-siren"
)
settings_poweroff = types.InlineKeyboardButton(
    text="⏻ Удаленно выключить камеру",
    callback_data="settings-poweroff"
)
settings_share = types.InlineKeyboardButton(
    text="👥 Предоставить доступ к камере",
    callback_data="settings-share"
)
def settings_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(settings_notifications)
    markup.add(settings_zone)
    markup.add(settings_talk)
    markup.add(settings_power_modes)
    markup.add(settings_night_vision)
    markup.add(settings_led)
    markup.add(settings_flip)
    markup.add(settings_siren)
    markup.add(settings_poweroff)
    markup.add(settings_share)
    return markup


faq_net = types.InlineKeyboardButton(text="📶 Нет подключения к сети", callback_data="faq-net")
faq_push = types.InlineKeyboardButton(text="🔕 Не приходят уведомления", callback_data="faq-push")
faq_sd   = types.InlineKeyboardButton(text="💾 Не записывает на флешку", callback_data="faq-sd")
faq_stream = types.InlineKeyboardButton(text="📺 Трансляция тормозит/не запускается", callback_data="faq-stream")
faq_battery = types.InlineKeyboardButton(text="🔋 Быстро садится батарея", callback_data="faq-battery")
faq_reset   = types.InlineKeyboardButton(text="🔄 Перезагрузка и сброс", callback_data="faq-reset")
faq_qr      = types.InlineKeyboardButton(text="📵 Не сканируется QR-код", callback_data="faq-qr")
faq_sound   = types.InlineKeyboardButton(text="🔇 Проблемы со звуком", callback_data="faq-sound")

def faq_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(faq_net)
    kb.add(faq_push)
    kb.add(faq_sd)
    kb.add(faq_stream)
    kb.add(faq_battery)
    kb.add(faq_reset)
    kb.add(faq_qr)
    kb.add(faq_sound)
    return kb


tips_hide_cam    = types.InlineKeyboardButton(text="🏠 Как спрятать камеру?", callback_data="tips-hide_cam")
tips_dv_mode     = types.InlineKeyboardButton(text="💾 Режим DV (запись без интернета)", callback_data="tips-dv_mode")
tips_car         = types.InlineKeyboardButton(text="🚗 Использование в автомобиле", callback_data="tips-car")
tips_dacha_winter= types.InlineKeyboardButton(text="❄️ Наблюдение за дачей зимой", callback_data="tips-dacha_winter")
tips_remote_sd   = types.InlineKeyboardButton(text="🎥 Смотреть записи с флешки удалённо", callback_data="tips-remote_sd")
tips_sim         = types.InlineKeyboardButton(text="📶 Рекомендации по SIM-картам", callback_data="tips-sim")
tips_auto_siren  = types.InlineKeyboardButton(text="🚨 Автоматическая сирена при обнаружении", callback_data="tips-auto_siren")
tips_false_alarms= types.InlineKeyboardButton(text="👁️ Как избежать ложных срабатываний?", callback_data="tips-false_alarms")

def tips_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(tips_hide_cam)
    kb.add(tips_dv_mode)
    kb.add(tips_car)
    kb.add(tips_dacha_winter)
    kb.add(tips_remote_sd)
    kb.add(tips_sim)
    kb.add(tips_auto_siren)
    kb.add(tips_false_alarms)
    return kb

# -----------------------------

# 🤝 Помогите нам стать лучше!
q0_yes_help = types.InlineKeyboardButton(text = 'Да, хочу помочь!', callback_data='yes')
q0_no_help = types.InlineKeyboardButton(text = 'Напомнить позже', callback_data='no')
def yes_no_menu():
    answer = types.InlineKeyboardMarkup()
    answer.add(q0_yes_help)
    answer.add(q0_no_help)
    return answer

# 1 вопрос
q1_l25    = types.InlineKeyboardButton(text='До 25 лет', callback_data='q1_l25')
q1_l2534  = types.InlineKeyboardButton(text='25-34 года', callback_data='q1_l2534')
q1_l3544  = types.InlineKeyboardButton(text='35-44 года', callback_data='q1_l3544')
q1_l4554  = types.InlineKeyboardButton(text='45-54 года', callback_data='q1_l4554')
q1_l55    = types.InlineKeyboardButton(text='55 лет и старше', callback_data='q1_l55')
def age_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(q1_l25)
    kb.add(q1_l2534)
    kb.add(q1_l3544)
    kb.add(q1_l4554)
    kb.add(q1_l55)
    return kb


# 2 вопрос
q2_man   = types.InlineKeyboardButton(text='Мужской', callback_data='q2_man')
q2_woman = types.InlineKeyboardButton(text='Женский', callback_data='q2_woman')
def sex_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(q2_man, q2_woman)
    return kb

# 3 вопрос — жизненная ситуация
q3_alone    = types.InlineKeyboardButton(text='Живу один/одна', callback_data='q3_alone')
q3_spouse   = types.InlineKeyboardButton(text='Супруг(а)', callback_data='q3_spouse')
q3_children = types.InlineKeyboardButton(text='Дети', callback_data='q3_children')
q3_parents  = types.InlineKeyboardButton(text='Родители или родственники', callback_data='q3_parents')
q3_pets     = types.InlineKeyboardButton(text='Домашние животные', callback_data='q3_pets')

def situation_menu():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(q3_alone, q3_spouse, q3_children, q3_parents, q3_pets)
    return kb


# 4 вопрос — для чего используется камера
q4_home       = types.InlineKeyboardButton(text='Безопасность дома/дачи', callback_data='q4_home')
q4_apartment  = types.InlineKeyboardButton(text='Наблюдение за квартирой', callback_data='q4_apartment')
q4_car        = types.InlineKeyboardButton(text='Наблюдение за автомобилем', callback_data='q4_car')
q4_pets       = types.InlineKeyboardButton(text='Наблюдение за питомцами', callback_data='q4_pets')
q4_children   = types.InlineKeyboardButton(text='Наблюдение за детьми', callback_data='q4_children')
q4_nanny      = types.InlineKeyboardButton(text='Контроль няни/уборщицы', callback_data='q4_nanny')
q4_staff      = types.InlineKeyboardButton(text='Контроль персонала', callback_data='q4_staff')
q4_other      = types.InlineKeyboardButton(text='Другое', callback_data='q4_other')

def purpose_menu():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(q4_home, q4_apartment, q4_car, q4_pets, q4_children, q4_nanny, q4_staff, q4_other)
    return kb

# ----------------------- ПОДДЕРЖКА
order_call = types.InlineKeyboardButton(text = '📞 Заказать обратную связь', callback_data='order_call')