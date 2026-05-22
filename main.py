import time
import json
import requests
import threading
from flask import Flask

app = Flask(__name__)

API_TOKEN = '8958456437:AAHj-__c9kp_vpQpXg5tpnJZOpsF3gon4Jc'
ADMIN_ID = 8694454879
URL = f'https://api.telegram.org/bot{API_TOKEN}/'
BOT_CONFIG = {'contact': '@не_указан', 'info_text': 'Используем только топовые аромки.'}
USER_STATES = {}


@app.route('/')
def home():
    return 'Bot is running!'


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


def get_main_menu(user_id):
    keyboard = [
        [{'text': '💨 Сделать заказ', 'callback_data': 'start_order'}],
        [{'text': 'ℹ️ О разливе', 'callback_data': 'info'}],
    ]
    if user_id == ADMIN_ID:
        keyboard.append([
            {'text': '⚙️ Админ-панель', 'callback_data': 'admin_main'}
        ])
    return {'inline_keyboard': keyboard}


def get_admin_menu():
    return {
        'inline_keyboard': [
            [{'text': '✍️ Изменить контакт', 'callback_data': 'admin_set_contact'}],
            [{'text': '📝 Изменить инфо', 'callback_data': 'admin_set_info'}],
            [{'text': '⬅️ В меню', 'callback_data': 'back_to_main'}],
        ]
    }


def get_strength_menu():
    return {
        'inline_keyboard': [
            [{'text': '⚡️ Salt (Солевой)', 'callback_data': 'str_salt'}],
            [{'text': '🌿 Classic (Щелочь)', 'callback_data': 'str_classic'}],
            [{'text': '⬅️ Отмена', 'callback_data': 'back_to_main'}],
        ]
    }


def get_districts_menu():
    return {
        'inline_keyboard': [
            [{'text': '📍 Район Балка', 'callback_data': 'dist_balka'}],
            [{'text': '⬅️ Отмена', 'callback_data': 'back_to_main'}],
        ]
    }


def get_balka_places():
    return {
        'inline_keyboard': [
            [{'text': '✈️ Самолет', 'callback_data': 'place_Самолет'}],
            [{'text': '🏪 Шериф 16', 'callback_data': 'place_Шериф 16'}],
            [{'text': '🛍 Рынок', 'callback_data': 'place_Колкотовый Рынок'}],
            [{'text': '⬅️ Назад', 'callback_data': 'start_order'}],
        ]
    }


def get_confirm_menu():
    return {
        'inline_keyboard': [
            [{'text': '✅ Отправить админу', 'callback_data': 'send_order_final'}],
            [{'text': '❌ Отменить всё', 'callback_data': 'back_to_main'}],
        ]
    }


def handle_update(update):
    global USER_STATES, BOT_CONFIG

    if 'message' in update:
        msg = update['message']
        chat_id = msg['chat']['id']
        text = msg.get('text', '').strip()

        if text == '/start':
            USER_STATES[chat_id] = {}
            send_msg(
                chat_id,
                'Привет! 👋\n\nДобро пожаловать в бот *Разливала*.\nГотов сделать сочный замес?',
                reply_markup=get_main_menu(chat_id),
            )
            return

        if chat_id in USER_STATES:
            current_state = USER_STATES[chat_id].get('state')

            if current_state == 'wait_volume':
                USER_STATES[chat_id]['volume'] = text
                USER_STATES[chat_id]['state'] = 'wait_strength'
                send_msg(
                    chat_id,
                    f'Выбран объем: *{text}*\n\nТеперь выбери тип никотина:',
                    reply_markup=get_strength_menu(),
                )
                return

            if current_state == 'admin_wait_contact' and chat_id == ADMIN_ID:
                BOT_CONFIG['contact'] = text
                USER_STATES[chat_id] = {}
                send_msg(chat_id, f'✅ Контакт изменен на: `{text}`', reply_markup=get_admin_menu())
                return

            if current_state == 'admin_wait_info' and chat_id == ADMIN_ID:
                BOT_CONFIG['info_text'] = text
                USER_STATES[chat_id] = {}
                send_msg(chat_id, '✅ Текст описания изменен!', reply_markup=get_admin_menu())
                return

    elif 'callback_query' in update:
        call = update['callback_query']
        chat_id = call['message']['chat']['id']
        msg_id = call['message']['message_id']
        data = call['data']

        if chat_id not in USER_STATES:
            USER_STATES[chat_id] = {}

        if data == 'back_to_main':
            USER_STATES[chat_id] = {}
            edit_msg(chat_id, msg_id, 'Главное меню:', reply_markup=get_main_menu(chat_id))
            return

        if data == 'info':
            text_info = (
                f'ℹ️ *О нашем разливе:*\n{BOT_CONFIG["info_text"]}\n\nПо всем вопросам: {BOT_CONFIG["contact"]}'
            )
            edit_msg(
                chat_id,
                msg_id,
                text_info,
                reply_markup={'inline_keyboard': [[{'text': '⬅️ Назад', 'callback_data': 'back_to_main'}]]},
            )
            return

        if data == 'start_order':
            USER_STATES[chat_id]['state'] = 'choose_district'
            edit_msg(chat_id, msg_id, '📍 Выбери район для встречи:', reply_markup=get_districts_menu())
            return

        if data == 'dist_balka':
            USER_STATES[chat_id]['district'] = 'Балка'
            edit_msg(chat_id, msg_id, '✈️ Выбери конкретное место на Балке:', reply_markup=get_balka_places())
            return

        if data.startswith('place_'):
            place = data.replace('place_', '')
            USER_STATES[chat_id]['place'] = place
            USER_STATES[chat_id]['state'] = 'wait_volume'
            send_msg(
                chat_id,
                f'Место встречи: *Балка ({place})*\n\n✍️ **Напиши в чат желаемый объем** (например: `30 мл`):',
            )
            return

        if data.startswith('str_'):
            nic = 'Солевой ✨' if 'salt' in data else 'Щелочь 🌿'
            USER_STATES[chat_id]['nicotine'] = nic
            info = USER_STATES[chat_id]
            order_text = (
                '🛒 **Проверь заказ:**\n\n'
                f'📍 Район: `{info.get("district")}`\n'
                f'🏢 Место: `{info.get("place")}`\n'
                f'🧪 Объем: `{info.get("volume")}`\n'
                f'⚡️ Никотин: `{info.get("nicotine")}`\n\nОтправляем?'
            )
            edit_msg(chat_id, msg_id, order_text, reply_markup=get_confirm_menu())
            return

        if data == 'send_order_final':
            info = USER_STATES[chat_id]
            user = call['from']
            username = f"@{user['username']}" if user.get('username') else 'Нет юзернейма'
            admin_text = (
                '🚨 **НОВЫЙ ЗАКАЗ!**\n\n'
                f'👤 Клиент: {user.get("first_name", "")} ({username})\n'
                f'🆔 ID: `{user["id"]}`\n\n'
                f'📍 Место: {info.get("district")} - {info.get("place")}\n'
                f'📦 Объем: {info.get("volume")}\n'
                f'🧪 Тип: {info.get("nicotine")}'
            )
            send_msg(ADMIN_ID, admin_text)
            edit_msg(
                chat_id,
                msg_id,
                '✅ **Заказ успешно отправлен!**\n\nАдмин свяжется с тобой.',
                reply_markup={'inline_keyboard': [[{'text': '📱 В меню', 'callback_data': 'back_to_main'}]]},
            )
            USER_STATES[chat_id] = {}
            return

        if data == 'admin_main' and chat_id == ADMIN_ID:
            edit_msg(
                chat_id,
                msg_id,
                f'⚙️ **Панель управления**\n\nТекущий контакт: {BOT_CONFIG["contact"]}\n\nВыбери действие:',
                reply_markup=get_admin_menu(),
            )
            return

        if data == 'admin_set_contact' and chat_id == ADMIN_ID:
            USER_STATES[chat_id]['state'] = 'admin_wait_contact'
            send_msg(chat_id, '✍️ **Напиши в чат новый контакт для связи:**')
            return

        if data == 'admin_set_info' and chat_id == ADMIN_ID:
            USER_STATES[chat_id]['state'] = 'admin_wait_info'
            send_msg(chat_id, '📝 **Напиши в чат новый текст описания:**')
            return


def bot_polling():
    offset = 0
    while True:
        try:
            res = requests.get(URL + f'getUpdates?offset={offset}&timeout=10').json()
            if 'result' in res:
                for update in res['result']:
                    handle_update(update)
                    offset = update['update_id'] + 1
        except Exception:
            pass
        time.sleep(1)


polling_thread = threading.Thread(target=bot_polling)
polling_thread.daemon = True
polling_thread.start()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
