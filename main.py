import os
import time
import json
import threading
import requests
from flask import Flask, request

# ================= КОНФИГУРАЦИЯ =================
API_TOKEN = "7303036437:AAEjE0S8C4b7z_P_2Z6S1m-H7Wf9wN23tG8"  # Твой токен
ADMIN_ID = 6386866418  # Твой ID админа
# ================================================

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    return "Bot is running"

URL = f"https://api.telegram.org/bot{API_TOKEN}/"
BOT_CONFIG = {"contact": "Напиши админу", "info_text": "Текст о разливе"}
USER_STATES = {}

def send_msg(chat_id, text, reply_markup=None):
    data = {'chat_id': chat_id, 'text': text, 'parse_mode': 'Markdown'}
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    try:
        requests.post(URL + 'sendMessage', json=data)
    except Exception:
        pass


def edit_msg(chat_id, message_id, text, reply_markup=None):
    data = {
        'chat_id': chat_id,
        'message_id': message_id,
        'text': text,
        'parse_mode': 'Markdown',
    }
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    try:
        requests.post(URL + 'editMessageText', json=data)
    except Exception:
        pass


def get_main_menu(chat_id):
    keyboard = [
        [{"text": "💨 Сделать заказ", "callback_data": "start_order"}],
        [{"text": "ℹ️ Информация", "callback_data": "info"}],
    ]
    if str(chat_id) == str(ADMIN_ID):
        keyboard.append([{"text": "⚙️ Админ-панель", "callback_data": "admin_main"}])
    return {"inline_keyboard": keyboard}


def get_districts_menu():
    return {"inline_keyboard": [[{"text": "🏢 Балка", "callback_data": "dist_balka"}]]}


def get_balka_places():
    return {"inline_keyboard": [
        [{"text": "📍 Тернополь", "callback_data": "place_ternopol"}],
        [{"text": "📍 Орион", "callback_data": "place_orion"}],
        [{"text": "⬅️ Назад", "callback_data": "start_order"}],
    ]}


def get_strength_menu():
    return {"inline_keyboard": [
        [{"text": "✨ Солевой никотин", "callback_data": "str_salt"}],
        [{"text": "🌿 Щелочной никотин", "callback_data": "str_organic"}],
    ]}


def get_confirm_menu():
    return {"inline_keyboard": [
        [{"text": "✅ Отправить заказ", "callback_data": "send_order_final"}],
        [{"text": "❌ Отмена", "callback_data": "back_to_main"}],
    ]}


def get_admin_menu():
    return {"inline_keyboard": [
        [{"text": "✏️ Изменить контакт", "callback_data": "admin_set_contact"}],
        [{"text": "✏️ Изменить инфо", "callback_data": "admin_set_info"}],
        [{"text": "📱 В меню", "callback_data": "back_to_main"}],
    ]}


def handle_update(update):
    global USER_STATES, BOT_CONFIG

    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        text = msg.get("text", "").strip()
        if text == "/start":
            USER_STATES[chat_id] = {}
            send_msg(
                chat_id,
                "Привет! 👋\n\nДобро пожаловать в бот *Разливала*.\nГотов сделать сочный замес?",
                reply_markup=get_main_menu(chat_id),
            )
            return
                                                                                                                                                                                                                                                                                                                                                        
        if chat_id in USER_STATES:
            current_state = USER_STATES[chat_id].get("state")
            if current_state == "wait_volume":
                USER_STATES[chat_id]["volume"] = text
                USER_STATES[chat_id]["state"] = "wait_strength"
                send_msg(
                    chat_id,
                    f"Выбран объем: *{text}*\n\nТеперь выбери тип никотина:",
                    reply_markup=get_strength_menu(),
                )
                return
            elif current_state == "admin_wait_contact" and chat_id == ADMIN_ID:
                BOT_CONFIG["contact"] = text
                USER_STATES[chat_id] = {}
                send_msg(chat_id, f"✅ Контакт изменен на: `{text}`", reply_markup=get_admin_menu())
                return
            elif current_state == "admin_wait_info" and chat_id == ADMIN_ID:
                BOT_CONFIG["info_text"] = text
                USER_STATES[chat_id] = {}
                send_msg(chat_id, "✅ Текст описания изменен!", reply_markup=get_admin_menu())
                return
    elif "callback_query" in update:
        call = update["callback_query"]
        chat_id = call["message"]["chat"]["id"]
        msg_id = call["message"]["message_id"]
        data = call["data"]
        if chat_id not in USER_STATES:
            USER_STATES[chat_id] = {}

        if data == "back_to_main":
            USER_STATES[chat_id] = {}
            edit_msg(chat_id, msg_id, "Главное меню:", reply_markup=get_main_menu(chat_id))
        elif data == "info":
            text_info = f"ℹ️ *О нашем разливе:*\n{BOT_CONFIG['info_text']}\n\nПо всем вопросам: {BOT_CONFIG['contact']}"
            edit_msg(chat_id, msg_id, text_info, reply_markup={"inline_keyboard": [[{"text": "⬅️ Назад", "callback_data": "back_to_main"}]]})
        elif data == "start_order":
            USER_STATES[chat_id]["state"] = "choose_district"
            edit_msg(chat_id, msg_id, "📍 Выбери район для встречи:", reply_markup=get_districts_menu())
        elif data == "dist_balka":
            USER_STATES[chat_id]["district"] = "Балка"
            edit_msg(chat_id, msg_id, "✈️ Выбери конкретное место на Балке:", reply_markup=get_balka_places())
        elif data.startswith("place_"):
            place = data.replace("place_", "")
            USER_STATES[chat_id]["place"] = "Тернополь" if place == "ternopol" else "Орион"
            USER_STATES[chat_id]["state"] = "wait_volume"
            send_msg(chat_id, f"Место встречи: *Балка ({USER_STATES[chat_id]['place']})*\n\n✍️ **Напиши в чат желаемый объем** (например: `30 мл`):")
        elif data.startswith("str_"):
            nic = "Солевой ✨" if "salt" in data else "Щелочь 🌿"
            USER_STATES[chat_id]["nicotine"] = nic
            info = USER_STATES[chat_id]
            order_text = f"🛒 **Проверь заказ:**\n\n📍 Район: `{info.get('district')}`\n🏢 Место: `{info.get('place')}`\n🧪 Объем: `{info.get('volume')}`\n⚡️ Никотин: `{info.get('nicotine')}`\n\nОтправляем?"
            edit_msg(chat_id, msg_id, order_text, reply_markup=get_confirm_menu())
        elif data == "send_order_final":
            info = USER_STATES[chat_id]
            user = call["from"]
            username = f"@{user['username']}" if "username" in user else "Нет юзернейма"
            admin_text = f"🚨 **НОВЫЙ ЗАКАЗ!**\n\n👤 Клиент: {user.get('first_name', '')} ({username})\n🆔 ID: `{user['id']}`\n\n📍 Место: {info.get('district')} - {info.get('place')}\n📦 Объем: {info.get('volume')}\n🧪 Тип: {info.get('nicotine')}"
            send_msg(ADMIN_ID, admin_text)
            edit_msg(chat_id, msg_id, "✅ **Заказ успешно отправлен!**\n\nАдмин свяжется с тобой.", reply_markup={"inline_keyboard": [[{"text": "📱 В меню", "callback_data": "back_to_main"}]]})
            USER_STATES[chat_id] = {}
        elif data == "admin_main":
            edit_msg(chat_id, msg_id, f"⚙️ **Панель управления**\n\nТекущий контакт: {BOT_CONFIG['contact']}\n\nВыбери действие:", reply_markup=get_admin_menu())
        elif data == "admin_set_contact":
            USER_STATES[chat_id]["state"] = "admin_wait_contact"
            send_msg(chat_id, "✍️ **Напиши в чат новый контакт для связи:**")
        elif data == "admin_set_info":
            USER_STATES[chat_id]["state"] = "admin_wait_info"
            send_msg(chat_id, "📝 **Напиши в чат новый текст описания:**")


def bot_polling():
    offset = 0
    while True:
        try:
            res = requests.get(URL + f"getUpdates?offset={offset}&timeout=10").json()
            if "result" in res:
                for update in res["result"]:
                    handle_update(update)
                    offset = update["update_id"] + 1
        except Exception:
            pass
        time.sleep(1)

if __name__ == '__main__':
    polling_thread = threading.Thread(target=bot_polling)
    polling_thread.daemon = True
    polling_thread.start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)