# -*- coding: utf-8 -*-
import telebot
from telebot import types
from bs4 import BeautifulSoup
import requests
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import Select
import os
import time
import urllib.request
from datetime import datetime
import sys
import logging
import threading
from lxml import etree


#logging
logging.basicConfig(filename='example.log', encoding='utf-8', format='[%(asctime)s] {%(pathname)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.DEBUG)
logging.debug('This message should go to the log file')
logging.info('So should this')
logging.warning('And this, too')
logging.error('And non-ASCII stuff, too, like Øresund and Malmö')

#реклама
reklama = '✔️@JannaDark13✔️\n🌐 Сотрудничество по записям в любой ВЦ .\n\n➡️ Запишем в Визовый Центр Польши(Любой тип визы) ‼️\n\n📌Виза в Испанию🇪🇸, Францию🇫🇷, Венгрию🇭🇺,Грецию 🇬🇷,Болгарию🇧🇬,Италию🇮🇹'
#версия
Version = '2.8'

DB_FILE = 'car_data.txt'

new_users_count = 1697

#токен
bot = telebot.TeleBot('6238383563:AAE1NSEGa19_Sz8usDSh8O93zd8Irv5vhDA')

#источники
url = 'https://www.cnbc.com/quotes/EUR='
url_usd = 'https://www.cnbc.com/quotes/EUR='
url1 = 'https://select.by/kursy-valyut/natsbank-rb'
url2 = 'https://weather.rambler.ru/v-minske/now/'
url2_1 = 'https://weather.rambler.ru/v-minske/today/'
url3 = 'https://weather.rambler.ru/v-grodno/now/'
url3_1 = 'https://weather.rambler.ru/v-grodno/today/'
url4 = 'https://weather.rambler.ru/v-breste/now/'
url4_1 = 'https://weather.rambler.ru/v-breste/today/'
url5 = 'https://weather.rambler.ru/v-vitebske/now/'
url5_1 = 'https://weather.rambler.ru/v-vitebske/today/'
url6 = 'https://weather.rambler.ru/v-gomele/now/'
url6_1 = 'https://weather.rambler.ru/v-gomele/today/'
url7 = 'https://weather.rambler.ru/v-mogilyove/now/'
url7_1 = 'https://weather.rambler.ru/v-mogilyove/today/'
url8 = 'https://mon.declarant.by/zone'
url9 = 'https://euroby.info/onlinecam/privalka/last.jpg'
url12 = 'https://forsage.by/auto/fuel-dynamics.html'
url15 = 'https://grodno.bankibel.by/kursy-valut'
url16 = 'https://bankibel.by/kursy-valut/minsk'
url17 = 'https://brest.bankibel.by/kursy-valut'
url18 = 'https://grodno.bankibel.by/kursy-valut/evro'
url19 = 'https://brest.bankibel.by/kursy-valut/evro'
url20 = 'https://bankibel.by/kursy-valut/evro/minsk'
url21 = 'https://mon.declarant.by/zone/brest-bts'
url22 = 'https://mon.declarant.by/zone/benyakoni'
url23 = 'https://mon.declarant.by/zone/kamennii-log'
url24 = 'https://mon.declarant.by/zone/grigorovschina'
url25 = 'https://mon.declarant.by/zone/kozlovichi'


def process_car_number(message):
    regnum_search = message.text.strip()
    if regnum_search == 'На главную ↩':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    else:
        find_car_info(regnum_search, message.chat.id, message)
    


def get_exchange_rates():
        url = "https://select.by/kursy-valyut/natsbank-rb"
        response = requests.get(url)
        response.raise_for_status()  # Проверяем успешность запроса
        soup = BeautifulSoup(response.text, "html.parser")

        rates = {}
        table = soup.find("table", id="table-currencies")
        rows = table.find("tbody").find_all("tr")

        for row in rows:
            currency_name = row.find("td", class_="pl-3").text.strip()
            units = row.find("td", class_="text-right").text.strip()
            rate = row.find("td", class_="pr-3").find("span", itemprop="price").text.strip()
            rates[currency_name] = (units, float(rate.replace(",", ".")))

        return rates

def save_to_db(regnum, user_id, order_id):
    with open(DB_FILE, 'a') as db:
        db.write(f"{regnum},{user_id},{order_id}\n")

# Функция для поиска информации по номеру машины
def find_car_info(regnum_search, chat_id, message):
    url = "https://belarusborder.by/info/monitoring-new?token=test&checkpointId=a9173a85-3fc0-424c-84f0-defa632481e4"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        car_queue = data.get("carLiveQueue", [])

        if len(car_queue) == 0:
            bot.send_message(chat_id, "🚫 Нет данных о живой очереди машин.")
            return

        first_car_time = None  # Время регистрации первой машины
        last_order_id = 1999  # Начальное значение order_id

        # Найти информацию о первой машине и машине с номером regnum_search
        first_car_registration_date = None
        order_id = None
        registration_date = None

        for car in car_queue:
            if car.get("order_id") == 1:
                first_car_registration_date = car.get("registration_date")
            if car.get("regnum") == regnum_search:
                order_id = car.get("order_id", "Не указан")
                registration_date = car.get("registration_date")
                save_to_db(regnum_search, chat_id, order_id)  # Сохраняем в базу

        if order_id is None:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(chat_id, f"<b>🚫 Машина с номером <code>{regnum_search}</code> не найдена в очереди.</b>", parse_mode='html', reply_markup=markup)
            return

        # Если найдена первая машина
        if first_car_registration_date is None:
            bot.send_message(chat_id, "🚫 Не удалось найти информацию о первой машине в очереди.", parse_mode='html')
            return

        # Преобразуем даты
        first_car_time = datetime.strptime(first_car_registration_date, "%H:%M:%S %d.%m.%Y")
        car_time = datetime.strptime(registration_date, "%H:%M:%S %d.%m.%Y")

        # Вычисляем общее количество автомобилей в очереди
        current_order_id = last_order_id
        while current_order_id > 0:
            found_last_car = any(car.get("order_id") == current_order_id for car in car_queue)
            if found_last_car:
                break
            current_order_id -= 1

        total_cars = current_order_id

        # Рассчитываем примерное время ожидания
        time_diff = car_time - first_car_time
        total_minutes = int(time_diff.total_seconds() // 60)
        wait_hours, wait_minutes = divmod(total_minutes, 60)

        # Отправляем информацию с улучшенным форматированием
        response_message = (
            f"<b>🚗 Номер машины:</b> <code>{regnum_search}</code>\n"
            f"<b>📋 Номер в очереди:</b> <code>{order_id}</code>\n"
            f"<b>🗓️ Дата и время регистрации:</b> <code>{registration_date}</code>\n"
            f"<b>🚦 Общее количество автомобилей в очереди:</b> <code>{total_cars}</code>\n"
            f"<b>⏳ Разница во времени с первой машиной:</b> <code>{wait_hours} ч. {wait_minutes} мин.</code>\n"
            f"<b>🔔 Вы начали отслеживание!</b>"
            f"<b>\n🌐Источник: mon.declarant.by/zone/brest-bts</b>"
        )
        bot.send_message(chat_id, response_message, parse_mode='html')

        # Запускаем поток для отслеживания очереди
        threading.Thread(target=track_queue, args=(chat_id, regnum_search, order_id, first_car_time)).start()
    else:
        bot.send_message(chat_id, f"❌ Ошибка при запросе данных: {response.status_code}")
        

tracking_active = {}

def send_message(chat_id, message, reply_markup=None):
    # Отправляем сообщение пользователю (замените на реальный вызов вашего API)
    print(f"Отправлено сообщение в {chat_id}: {message}")
    bot.send_message(chat_id, message, reply_markup=reply_markup, parse_mode='html')
    
tracking_active
def track_queue(chat_id, regnum_search, order_id, first_car_time):
    global tracking_active
    tracking_active[chat_id] = True  # Устанавливаем статус отслеживания для пользователя
    last_message_time = {
            1: None,
            2: None,
            3: None,
            4: None,
            5: None,
            7: None,
            9: None,
           10: None,
           12: None,
           15: None,
           18: None,
           20: None,
           30: None,
           "other": None  # Для остальных статусов
        }   

    # Таймеры в секундах для каждого номера очереди
    timers = {
        1: 300,   # 5 минут
        2: 600,   # 5 минут
        3: 600,   # 5 минут
        4: 600,   # 5 минут
        5: 600,   # 10 минут
        7: 900,   # 5 минут
        9: 1200,   # 5 минут
        10: 1200,  # 10 минут
        12: 1800,   # 5 минут
        15: 1800, # 15 минут
        18: 1800,   # 5 минут
        20: 1800, # 30 минут
        30: 1800  # 1 час
    }


    while tracking_active.get(chat_id, False):
        # Проверяем статус очереди каждую минуту
        url = "https://belarusborder.by/info/monitoring-new?token=test&checkpointId=a9173a85-3fc0-424c-84f0-defa632481e4"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            car_queue = data.get("carLiveQueue", [])
            user_queue_number = None
            car_time = None
            status = None

            # Проход по всем машинам в очереди, чтобы найти нужную
            for car in car_queue:
                if car.get("regnum") == regnum_search:
                    user_queue_number = car.get("order_id")
                    registration_date = car.get("registration_date")
                    car_time = datetime.strptime(registration_date, "%H:%M:%S %d.%m.%Y")
                    status = car.get("status")  # Получаем статус машины
                    break

            # Независимо от номера очереди проверяем статус
            if status == 3:  # Человек вызывается на Пункт Пропуска
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(chat_id, 
                                 f"<b>🚨 Вас вызывают в Пункт Пропуска! Номер машины: <code>{regnum_search}</code>\n\n✅ Отслеживание завершено. Возвращаемся в главное меню.</b>", 
                                 parse_mode='html', reply_markup=markup)
                tracking_active[chat_id] = False
                return  # Прекращаем выполнение функции после остановки отслеживания
            
            if user_queue_number == 1:
                if last_message_time[1] is None or (time.time() - last_message_time[1]) >= timers[1]:
                    bot.send_message(chat_id, 
                                     f"<b>❗Вы следующие на вызов в Пункт Пропуска!\n⚠️ Статус вашей очереди: <code>{user_queue_number}</code>\n🚗 Номер машины: <code>{regnum_search}</code></b>", 
                                     parse_mode='html')
                    last_message_time[1] = time.time()  # Обновляем время последнего сообщения

            # Уведомления для критических значений очереди 5, 10, 20, 30
            elif user_queue_number in timers and user_queue_number != 1:
                if last_message_time[user_queue_number] is None or (time.time() - last_message_time[user_queue_number]) >= timers[user_queue_number]:
                    bot.send_message(chat_id, 
                                     f"<b>⚠️ Статус вашей очереди: <code>{user_queue_number}</code>\n🚗 Номер машины: <code>{regnum_search}</code></b>", 
                                     parse_mode='html')
                    last_message_time[user_queue_number] = time.time()  # Обновляем время последнего сообщения

            # Уведомления по времени ожидания (каждые 60 минут для остальных статусов)
            if last_message_time["other"] is None or (time.time() - last_message_time["other"]) >= 3600:  # 60 минут
                if car_time:
                    # Уведомления по времени ожидания
                    time_diff = car_time - first_car_time
                    total_minutes = int(time_diff.total_seconds() // 60)
                    wait_hours, wait_minutes = divmod(total_minutes, 60)
                    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                    keyboard = types.KeyboardButton('Отмена отслеживания')
                    markup.add(keyboard)
                    bot.send_message(chat_id, (
                        f"🔔 Ваша очередь: <code>{user_queue_number}</code>\n"
                        f"🚗 Номер машины: <code>{regnum_search}</code>\n"
                        f"⏳ Разница во времени с первой машиной: <code>{wait_hours} ч. {wait_minutes} мин.</code>"
                    ), reply_markup=markup, parse_mode='html')
                    last_message_time["other"] = time.time()  # Обновляем время последнего сообщения

        else:
            bot.send_message(chat_id, f"❌ Ошибка при запросе данных: {response.status_code}")

        time.sleep(15)  # Ждем 20 секунд перед следующей проверкой статуса очереди

@bot.message_handler(func=lambda message: message.text == 'Отмена отслеживания')
def cancel_tracking(message):
    chat_id = message.chat.id
    if tracking_active.get(chat_id, False):
        tracking_active[chat_id] = False  # Остановить отслеживание
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(chat_id, "<b>✅ Отслеживание остановлено.</b>", reply_markup=markup, parse_mode='html')
    else:
        bot.send_message(chat_id, "<b>❌ Вы не отслеживаете никакую очередь.</b>", parse_mode='html')

    
#def handle_next_step1(message, regnum_search):
    #if message.text == "Начать отслеживание":
        # Отправляем приветственное сообщение и записываем данные в базу
        #user_id = message.chat.id  # Получаем Telegram user ID
        #status = "Отслеживание запущено"  # Устанавливаем начальный статус
        #add_car_record(regnum_search, user_id, status)
        #bot.send_message(message.chat.id, "Привет! Вы начали отслеживание.")
    #else:
        #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        #forcars = types.KeyboardButton('Водителям🚘')
       # weather = types.KeyboardButton('Погода☁️')
       # poddzerhkaproekta = types.KeyboardButton('Другое...')
        #exchrates = types.KeyboardButton('Курсы💱')
      #  visainfo = types.KeyboardButton('Визы🌍')
       # Services = types.KeyboardButton('Сервисы⚙️')
       # markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
       # bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
        

#тех_поддержка
@bot.message_handler(commands=['responseforsupport_k01f3adjiopsdfhuo235980123jvbehiu'])
def response(message):
    bot.send_message(message.chat.id, f'<b>напиши id</b>', parse_mode='html') 
    bot.register_next_step_handler(message, callback=response1)

def response1(message):
    global id
    id = message.text
    bot.send_message(message.chat.id, f'<b>Напиши решение:</b>', parse_mode='html') 
    bot.register_next_step_handler(message, callback=response2)
    
def response2(message):
    response = message.text
    chat_id_to_forward = id
    bot.send_message(chat_id_to_forward, f"<b>Поступил ответ по вашему вопросу:\n\n{response}</b>", parse_mode='html') 
    bot.send_message(message.chat.id, f"<b>Отправил✔️</b>", parse_mode='html') 


#тех_поддержка
@bot.message_handler(commands=['support'])
def support(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    nazad = types.KeyboardButton('На главную ↩')
    markup.add(nazad)
    bot.send_message(message.chat.id, '<b>Опишите, пожалуйста, проблему детально!\n\nЕсли нажали случайно, выберите "На главную ↩"</b>', parse_mode='html', reply_markup=markup)
    bot.register_next_step_handler(message, callback=tech_support)

@bot.message_handler(commands=['review'])
def support(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    nazad = types.KeyboardButton('На главную ↩')
    markup.add(nazad)
    bot.send_message(message.chat.id, '<b>Напишите свой отзыв одним сообщением и отправьте мне его, я сделаю его анонимным и перешлю создателю😀</b>', parse_mode='html', reply_markup=markup)
    bot.register_next_step_handler(message, callback=review_write)
    

        
    
    



known_users_file = 'known_users.txt'

# Функция для чтения известных пользователей из файла
def load_known_users():
    try:
        with open(known_users_file, 'r') as file:
            return set(int(line.strip()) for line in file.readlines())
    except FileNotFoundError:
        return set()

# Функция для сохранения известных пользователей в файл
def save_known_users(users):
    with open(known_users_file, 'w') as file:
        for user_id in users:
            file.write(str(user_id) + '\n')

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def handle_start(message):
    global new_users_count  # Объявляем, что будем изменять глобальную переменную
    user_id = message.from_user.id
    known_users = load_known_users()  # Загружаем известных пользователей из файла
    if user_id not in known_users:
        known_users.add(user_id)
        new_users_count += 1
        save_known_users(known_users)  # Сохраняем известных пользователей в файл
    sti = open('static/AnimatedSticker.tgs', 'rb')
    bot.send_sticker(message.chat.id, sti)
    bot.send_message(message.chat.id, f'<b>Привет, {message.from_user.first_name}! Я - Minty,и я постараюсь сделать всё, чтобы облегчить тебе жизнь😃</b> \n\n<b>Я помогу тебе:\n• узнать курсы валют\n• очереди на границах\n• пробки\n• подготовиться для подачи на визу\n• и многое другое!</b>\n\n<b>❗Обязательно подпишитесь ➡️ @DailyMint_information</b>\n\n<b>Социальные сети:\nInstagram ➡️ https://www.instagram.com/minty_news/ \nTiktok ➡️ https://www.tiktok.com/@minty_bot_by</b>\n\n<b>Нас уже опробовали ➡️ {new_users_count} человек</b>\n\n<i>Версия бота: {Version}</i>', parse_mode='html') 
    time.sleep(1)
    markup0 = types.ReplyKeyboardMarkup(resize_keyboard=True)
    da = types.KeyboardButton('ДА!😀')
    net = types.KeyboardButton('Нет😪')
    markup0.add(da, net)
    bot.send_message(message.chat.id, f'<b>Вы подписались на новостной канал Minty?🧐\n\nСсылка ➡️ https://t.me/DailyMint_information</b>', parse_mode='html', reply_markup=markup0) 
    bot.register_next_step_handler(message, callback=check_subscribe)



#проверяет_подписки
def check_subscribe(message):
    if message.text == 'ДА!😀':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather = types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Ура, ура, ура!😁\n\nСоциальные сети:\nInstagram ➡️ https://www.instagram.com/minty_news/ \nTiktok ➡️ https://www.tiktok.com/@minty_bot_by</b>', parse_mode='html', reply_markup=markup)
        bot.send_message(message.chat.id, '<b>Добро пожаловать в Minty🌿</b>', parse_mode='html', reply_markup=markup)
    else:
        markup1 = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather = types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup1.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Мы вас всегда ждём!😊\n\nСсылка ➡️ https://t.me/DailyMint_information</b>', parse_mode='html', reply_markup=markup1)
        bot.send_message(message.chat.id, '<b>Добро пожаловать в Minty🌿</b>', parse_mode='html')
 
 
#меню
@bot.message_handler(commands=["menu"])
def send(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    forcars = telebot.types.KeyboardButton('Водителям🚘')
    weather = telebot.types.KeyboardButton('Погода☁️')
    poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
    exchrates = telebot.types.KeyboardButton('Курсы💱')
    visainfo = telebot.types.KeyboardButton('Визы🌍')
    Services = types.KeyboardButton('Сервисы⚙️')
    markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
    bot.send_message(message.chat.id, f'<b>{message.from_user.first_name}, Вы перешли в главное меню😇</b>', parse_mode='html', reply_markup=markup)
    
@bot.message_handler(commands=["userscounterk01f3ad"])
def send(message):
    global counter
    bot.send_message(message.chat.id, f'users from 27.04: {counter}')


def forms_send(message):
    cntr = message.text
    if cntr == '🇬🇷Греция🇬🇷':
        destination = 'Visaforms/Греция_Шенген_Анкета.pdf'
        url = 'https://by-gr.gvcworld.eu/sites/default/files/paragraphs/quicklinks/202111/new_schengen_application_form_english_russian_ed_2021.pdf'
        urllib.request.urlretrieve(url, destination)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вот ваша анкета(анкеты) на визу</b>🤗", parse_mode='html', reply_markup=markup)
        bot.send_document(message.chat.id, open('Visaforms/Греция_Шенген_Анкета.pdf', 'rb'))
    elif cntr == '🇵🇱Польша🇵🇱':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вот ваша анкета(анкеты) на визу</b>🤗", parse_mode='html', reply_markup=markup)
        bot.send_document(message.chat.id, open('Visaforms/Польша_НАЦ_Анкета.pdf', 'rb'))
        bot.send_document(message.chat.id, open('Visaforms/Польша_ОБРАЗЕЦ_Нац_Анкета.pdf', 'rb'))
        bot.send_document(message.chat.id, open('Visaforms/Польша_ШЕНГЕН_Анкета.pdf', 'rb'))
        bot.send_document(message.chat.id, open('Visaforms/Польша_ОБРАЗЕЦ_Шенген_Анкета.pdf', 'rb'))
        a = random.randint(0, 12)
        if a == 1:
            bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
    elif cntr == '🇮🇹Италия🇮🇹':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вот ваша анкета(анкеты) на визу</b>🤗", parse_mode='html', reply_markup=markup)
        bot.send_document(message.chat.id, open('Visaforms/Италия_Шенген_Анкета.pdf', 'rb'))
        bot.send_document(message.chat.id, open('Visaforms/Италия_ОБРАЗЕЦ_Шенген_Анкета.pdf', 'rb'))
    elif cntr == '🇪🇸Испания🇪🇸':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вот ваша анкета(анкеты) на визу</b>🤗", parse_mode='html', reply_markup=markup)
        bot.send_document(message.chat.id, open('Visaforms/Иcпания_Шенген_Анкета.pdf', 'rb'))
        bot.send_document(message.chat.id, open('Visaforms/Иcпания_ОБРАЗЕЦ_Шенген_Анкета.pdf', 'rb'))
        a = random.randint(0, 12)
        if a == 1:
            bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
    elif cntr == '🇭🇺Венгрия🇭🇺':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вот ваша анкета(анкеты) на визу</b>🤗", parse_mode='html', reply_markup=markup)
        bot.send_document(message.chat.id, open('Visaforms/Венгрия_Шенген_Анкета.pdf', 'rb'))
        a = random.randint(0, 12)
        if a == 1:
            bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
    elif cntr == '🇩🇪Германия🇩🇪':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Визовая анкета в Германию заполняется через систему VIDEX: https://videx.diplo.de/videx/visum-erfassung/#/videx-kurzfristiger-aufenthalt</b>", parse_mode='html', reply_markup=markup)
    else:
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = telebot.types.KeyboardButton('Водителям🚘')
        weather = telebot.types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
        exchrates = telebot.types.KeyboardButton('Курсы💱')
        visainfo = telebot.types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, f'<b>{message.from_user.first_name}, Вы перешли в главное меню😇</b>', parse_mode='html', reply_markup=markup)


        




def review_write(message):
    answer = message.text
    if answer == 'На главную ↩':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    elif answer == '/menu':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    else:
        chat_id_to_forward = -1001917990541
        bot.send_message(chat_id_to_forward, answer)
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = telebot.types.KeyboardButton('Водителям🚘')
        weather = telebot.types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
        exchrates = telebot.types.KeyboardButton('Курсы💱')
        visainfo = telebot.types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, f'<b>Спасибо вам большое, {message.from_user.first_name}, за отзыв!\nОн успешно отправлен✅</b>', parse_mode='html', reply_markup=markup)
        
        


def tech_support(message):
    answer = message.text
    if answer == 'На главную ↩':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    else:
        chat_id_to_forward = -1001917990541
        bot.send_message(chat_id_to_forward, f'{answer}\n\n{message.from_user.first_name}\nID: <code>{message.from_user.id}</code>', parse_mode='html')
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = telebot.types.KeyboardButton('Водителям🚘')
        weather = telebot.types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
        exchrates = telebot.types.KeyboardButton('Курсы💱')
        visainfo = telebot.types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, f'<b>Спасибо большое за обращение, {message.from_user.first_name}!\nОно успешно отправлено и будет рассмотрено ближайшее время✅</b>', parse_mode='html', reply_markup=markup)
        
        
#Найс_Прайс

def NicePrice_prepare(message):
    if message.text == 'Поиск по названию🔍':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        nazad = types.KeyboardButton('На главную ↩')
        markup.add(nazad)
        bot.send_message(message.chat.id, '<b>Введите название искомого товара🔍</b>\n\n<i>Например: Reggia, Milka, Мука лидская и т.д.</i>', parse_mode='html', reply_markup=markup)
        bot.register_next_step_handler(message, callback=NicePrice1)
    elif message.text == 'Поиск по штрихкоду (EAN-13)🔍':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        nazad = types.KeyboardButton('На главную ↩')
        markup.add(nazad)
        bot.send_message(message.chat.id, 'Введите штрихкод в формате EAN13(13 цифр)\n\n<i>Например: 8076809576093</i>', parse_mode='html', reply_markup=markup)
        bot.register_next_step_handler(message, callback=NicePrice)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)


            


            
def NicePrice(message):
    ean13 = message.text
    if ean13 == 'На главную ↩':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    else:
        count1 = len(ean13)
        if count1 == 13:
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                url = f'https://infoprice.by/?search={ean13}'
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url)
                time.sleep(3)
                script = "document.body.style.zoom = '1.0'"
                driver.execute_script(script)
                scroll_right = 300  # Смещение вправо
                scroll_down = 100  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1.5)
                driver.save_screenshot('cena.png')      
                cena = open('cena.png', 'rb')
                whatis = driver.find_element(By.CLASS_NAME, 'description').text
                markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = telebot.types.KeyboardButton('Водителям🚘')
                weather = telebot.types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
                exchrates = telebot.types.KeyboardButton('Курсы💱')
                visainfo = telebot.types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                caption = f'<b>{whatis}\n\nИсточник: Infoprice.by</b>'
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.delete_message(message.chat.id, wait_message.message_id)
                bot.send_photo(message.chat.id, photo=cena, caption=caption, parse_mode='html', reply_markup=markup)
                driver.quit()
            except Exception as e:
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = telebot.types.KeyboardButton('Водителям🚘')
                weather = telebot.types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
                exchrates = telebot.types.KeyboardButton('Курсы💱')
                visainfo = telebot.types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Ничего не найдено😞, вот возможные причины:\n\n-Вы совершили ошибку в штрихкоде\n-Данного товара нет на сайте\n-Вы нарушили правило и пытались найти товар 18+</b>', parse_mode='html', reply_markup=markup)        
        else:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>❌Неправильно введён штрихкод❌</b>', parse_mode='html', reply_markup=markup)


def NicePrice1(message):
    name = message.text.strip()
    if name == 'На главную ↩':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
    else:   
        try:
            wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
            url = f'https://infoprice.by/?search={name}'
            chrome_options = Options()
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--disable-gpu')
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            time.sleep(3)
            script = "document.body.style.zoom = '1.0'"
            driver.execute_script(script)
            scroll_right = 300  # Смещение вправо
            scroll_down = 100  # Смещение вниз
            script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
            driver.execute_script(script_scroll)
            time.sleep(1.5)
            driver.save_screenshot('cena.png')      
            cena = open('cena.png', 'rb')
            markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = telebot.types.KeyboardButton('Водителям🚘')
            weather = telebot.types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
            exchrates = telebot.types.KeyboardButton('Курсы💱')
            visainfo = telebot.types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            caption = f'<b>Источник: Infoprice.by</b>'
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.delete_message(message.chat.id, wait_message.message_id)
            bot.send_photo(message.chat.id, photo=cena, caption=caption, parse_mode='html', reply_markup=markup)
            driver.quit()
        except Exception as e:
            bot.delete_message(message.chat.id, wait_message.message_id)
            markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = telebot.types.KeyboardButton('Водителям🚘')
            weather = telebot.types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = telebot.types.KeyboardButton('Другое...')
            exchrates = telebot.types.KeyboardButton('Курсы💱')
            visainfo = telebot.types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, f'<b>Ничего не найдено😞, вот возможные причины:\n\n-Вы совершили ошибку в штрихкоде\n-Данного товара нет на сайте\n-Вы нарушили правило и пытались найти товар 18+</b>', parse_mode='html', reply_markup=markup)

#Доллар_Гродно
def usd_4(message):
    if message.text == 'Да✅':
        result = requests.get(url15, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')

        banksusd = {
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
            }
        banksusdgive = {
                'МТБ-Банк': float(mtbankcourses[2].text),
                'Паритетбанк': float(paritetcourses[2].text),
                'РРБ': float(rrbcourses[2].text),
                'Сбербанк': float(sbercourses[2].text),
                'Статусбанк': float(statuscourses[2].text),
                'Технобанк': float(technocourses[2].text),
                'Нео Банк Азия': float(btacourses[2].text),
                'БНБ Банк': float(bnbcourses[2].text),
                'Белинвестбанк': float(belinvestcourses[2].text),
                'Белгазпромбанк': float(belgazpromcourses[2].text),
                'Беларусбанк': float(belaruscourses[2].text),
                'Белагропромбанк': float(belagropromcourses[2].text),
                'Банк Решение': float(resheniecourses[2].text),
                'Дабрабыт': float(dabrabytcourses[2].text),
               'ВТБ': float(vtbcourses[2].text),
               'БелВЭБ': float(belvebcourses[2].text),
               'Альфа-Банк': float(alfacourses[2].text),
               'Приорбанк': float(priorcourses[2].text)
               
        }
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Гродно:</b>\n\nКурсы сдачи Доллара💲 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusd.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Доллара💲 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusdgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)

    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)


#Доллар_Брест
def usd_1(message):
    if message.text == 'Да✅':
        result = requests.get(url17, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')


        banksusd = {
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
        }
        banksusdgive = {
            'МТБ-Банк': float(mtbankcourses[2].text),
            'Паритетбанк': float(paritetcourses[2].text),
            'РРБ': float(rrbcourses[2].text),
            'Сбербанк': float(sbercourses[2].text),
            'Статусбанк': float(statuscourses[2].text),
            'Технобанк': float(technocourses[2].text),
            'Нео Банк Азия': float(btacourses[2].text),
            'БНБ Банк': float(bnbcourses[2].text),
            'Белинвестбанк': float(belinvestcourses[2].text),
            'Белгазпромбанк': float(belgazpromcourses[2].text),
            'Беларусбанк': float(belaruscourses[2].text),
            'Белагропромбанк': float(belagropromcourses[2].text),
            'Банк Решение': float(resheniecourses[2].text),
            'Дабрабыт': float(dabrabytcourses[2].text),
            'ВТБ': float(vtbcourses[2].text),
            'БелВЭБ': float(belvebcourses[2].text),
            'Альфа-Банк': float(alfacourses[2].text),
            'Приорбанк': float(priorcourses[2].text)
            }

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Бресте:</b>\n\nКурсы сдачи Доллара💲 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusd.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Доллара💲 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusdgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)

    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
        
#Доллар_Минск
def usd_7(message):
    if message.text == 'Да✅':
        result = requests.get(url16, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bsb = soup.find('tr', class_='tr_open_36')
        bsbcourses = bsb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')

        banksusd = {
            'БСБ-банк': float(bsbcourses[1].text),
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
        }
        banksusdgive = {
            'БСБ-банк': float(bsbcourses[2].text),
            'МТБ-Банк': float(mtbankcourses[2].text),
            'Паритетбанк': float(paritetcourses[2].text),
            'РРБ': float(rrbcourses[2].text),
            'Сбербанк': float(sbercourses[2].text),
            'Статусбанк': float(statuscourses[2].text),
            'Технобанк': float(technocourses[2].text),
            'Нео Банк Азия': float(btacourses[2].text),
            'БНБ Банк': float(bnbcourses[2].text),
            'Белинвестбанк': float(belinvestcourses[2].text),
            'Белгазпромбанк': float(belgazpromcourses[2].text),
            'Беларусбанк': float(belaruscourses[2].text),
            'Белагропромбанк': float(belagropromcourses[2].text),
            'Банк Решение': float(resheniecourses[2].text),
            'Дабрабыт': float(dabrabytcourses[2].text),
            'ВТБ': float(vtbcourses[2].text),
            'БелВЭБ': float(belvebcourses[2].text),
            'Альфа-Банк': float(alfacourses[2].text),
            'Приорбанк': float(priorcourses[2].text)
        }
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Минске:</b>\n\nКурсы сдачи Доллара💲 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusd.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Доллара💲 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(banksusdgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)

    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню🤗</b>", parse_mode='html', reply_markup=markup)

#Евро_Гродно       
def eur_4(message):
    if message.text == 'Да✅':
        result = requests.get(url18, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')

        bankseur = {
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
            }
        bankseurgive = {
            'МТБ-Банк': float(mtbankcourses[2].text),
            'Паритетбанк': float(paritetcourses[2].text),
            'РРБ': float(rrbcourses[2].text),
            'Сбербанк': float(sbercourses[2].text),
            'Статусбанк': float(statuscourses[2].text),
            'Технобанк': float(technocourses[2].text),
            'Нео Банк Азия': float(btacourses[2].text),
            'БНБ Банк': float(bnbcourses[2].text),
            'Белинвестбанк': float(belinvestcourses[2].text),
            'Белгазпромбанк': float(belgazpromcourses[2].text),
            'Беларусбанк': float(belaruscourses[2].text),
            'Белагропромбанк': float(belagropromcourses[2].text),
            'Банк Решение': float(resheniecourses[2].text),
            'Дабрабыт': float(dabrabytcourses[2].text),
            'ВТБ': float(vtbcourses[2].text),
            'БелВЭБ': float(belvebcourses[2].text),
            'Альфа-Банк': float(alfacourses[2].text),
            'Приорбанк': float(priorcourses[2].text)
               
        }

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Гродно:</b>\n\nКурсы сдачи Евро💶 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseur.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Евро💶 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseurgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)



    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)

def eurusd_4(message):
    if message.text == 'Да✅':
        result = requests.get(url18, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        #techno = soup.find('tr', class_='tr_open_62')
        #technocourses = techno.find_all('td')

        bankseur = {
            'МТБ-Банк': float(mtbankcourses[3].text),
            'Паритетбанк': float(paritetcourses[3].text),
            'РРБ': float(rrbcourses[3].text),
            'Сбербанк': float(sbercourses[3].text),
            'Статусбанк': float(statuscourses[3].text),
            #'Технобанк': float(technocourses[3].text),
            'Нео Банк Азия': float(btacourses[3].text),
            'БНБ Банк': float(bnbcourses[3].text),
            'Белинвестбанк': float(belinvestcourses[3].text),
            'Белгазпромбанк': float(belgazpromcourses[3].text),
            'Беларусбанк': float(belaruscourses[3].text),
            'Белагропромбанк': float(belagropromcourses[3].text),
            'Банк "Решение"': float(resheniecourses[3].text),
            'Дабрабыт': float(dabrabytcourses[3].text),
            'ВТБ': float(vtbcourses[3].text),
            'БелВЭБ': float(belvebcourses[3].text),
            'Альфа-Банк': float(alfacourses[3].text),
            'Приорбанк': float(priorcourses[3].text)
            }
        bankseurgive = {
            'МТБ-Банк': float(mtbankcourses[4].text),
            'Паритетбанк': float(paritetcourses[4].text),
            'РРБ': float(rrbcourses[4].text),
            'Сбербанк': float(sbercourses[4].text),
            'Статусбанк': float(statuscourses[4].text),
            #'Технобанк': float(technocourses[4].text),
            'Нео Банк Азия': float(btacourses[4].text),
            'БНБ Банк': float(bnbcourses[4].text),
            'Белинвестбанк': float(belinvestcourses[4].text),
            'Белгазпромбанк': float(belgazpromcourses[4].text),
            'Беларусбанк': float(belaruscourses[4].text),
            'Белагропромбанк': float(belagropromcourses[4].text),
            'Банк Решение': float(resheniecourses[4].text),
            'Дабрабыт': float(dabrabytcourses[4].text),
            'ВТБ': float(vtbcourses[4].text),
            'БелВЭБ': float(belvebcourses[4].text),
            'Альфа-Банк': float(alfacourses[4].text),
            'Приорбанк': float(priorcourses[4].text)
               
        }

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Гродно:</b>\n\nКурсы сдачи €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseur.items(), key=lambda item: item[1], reverse=True)) + "</b>\n\nКурсы покупки €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseurgive.items(), key=lambda item: item[1])) + "</b>", parse_mode='html', reply_markup=markup)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
        
def eurusd_1(message):
    if message.text == 'Да✅':
        result = requests.get(url19, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        #techno = soup.find('tr', class_='tr_open_62')
        #technocourses = techno.find_all('td')

        bankseur = {
            'МТБ-Банк': float(mtbankcourses[3].text),
            'Паритетбанк': float(paritetcourses[3].text),
            'РРБ': float(rrbcourses[3].text),
            'Сбербанк': float(sbercourses[3].text),
            'Статусбанк': float(statuscourses[3].text),
          #  'Технобанк': float(technocourses[3].text),
            'Нео Банк Азия': float(btacourses[3].text),
            'БНБ Банк': float(bnbcourses[3].text),
            'Белинвестбанк': float(belinvestcourses[3].text),
            'Белгазпромбанк': float(belgazpromcourses[3].text),
            'Беларусбанк': float(belaruscourses[3].text),
            'Белагропромбанк': float(belagropromcourses[3].text),
            'Банк "Решение"': float(resheniecourses[3].text),
            'Дабрабыт': float(dabrabytcourses[3].text),
            'ВТБ': float(vtbcourses[3].text),
            'БелВЭБ': float(belvebcourses[3].text),
            'Альфа-Банк': float(alfacourses[3].text),
            'Приорбанк': float(priorcourses[3].text)
        }
        bankseurgive = {
            'МТБ-Банк': float(mtbankcourses[4].text),
            'Паритетбанк': float(paritetcourses[4].text),
            'РРБ': float(rrbcourses[4].text),
            'Сбербанк': float(sbercourses[4].text),
            'Статусбанк': float(statuscourses[4].text),
          #  'Технобанк': float(technocourses[4].text),
            'Нео Банк Азия': float(btacourses[4].text),
            'БНБ Банк': float(bnbcourses[4].text),
            'Белинвестбанк': float(belinvestcourses[4].text),
            'Белгазпромбанк': float(belgazpromcourses[4].text),
            'Беларусбанк': float(belaruscourses[4].text),
            'Белагропромбанк': float(belagropromcourses[4].text),
            'Банк Решение': float(resheniecourses[4].text),
            'Дабрабыт': float(dabrabytcourses[4].text),
            'ВТБ': float(vtbcourses[4].text),
            'БелВЭБ': float(belvebcourses[4].text),
            'Альфа-Банк': float(alfacourses[4].text),
            'Приорбанк': float(priorcourses[4].text)
        }
 

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Бресте:</b>\n\nКурсы сдачи €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseur.items(), key=lambda item: item[1], reverse=True)) + "</b>\n\nКурсы покупки €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseurgive.items(), key=lambda item: item[1])) + "</b>", parse_mode='html', reply_markup=markup)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)


def eurusd_7(message):
    if message.text == 'Да✅':
        result = requests.get(url20, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bsb = soup.find('tr', class_='tr_open_36')
        bsbcourses = bsb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
       # techno = soup.find('tr', class_='tr_open_62')
       # technocourses = techno.find_all('td')
            
        bankseur = {
            'БСБ-банк': float(bsbcourses[3].text),
            'МТБ-Банк': float(mtbankcourses[3].text),
            'Паритетбанк': float(paritetcourses[3].text),
            'РРБ': float(rrbcourses[3].text),
            'Сбербанк': float(sbercourses[3].text),
            'Статусбанк': float(statuscourses[3].text),
          #  'Технобанк': float(technocourses[3].text),
            'Нео Банк Азия': float(btacourses[3].text),
            'БНБ Банк': float(bnbcourses[3].text),
            'Белинвестбанк': float(belinvestcourses[3].text),
            'Белгазпромбанк': float(belgazpromcourses[3].text),
            'Беларусбанк': float(belaruscourses[3].text),
            'Белагропромбанк': float(belagropromcourses[3].text),
            'Банк "Решение"': float(resheniecourses[3].text),
            'Дабрабыт': float(dabrabytcourses[3].text),
            'ВТБ': float(vtbcourses[3].text),
            'БелВЭБ': float(belvebcourses[3].text),
            'Альфа-Банк': float(alfacourses[3].text),
            'Приорбанк': float(priorcourses[3].text)
                
            }
        bankseurgive = {
            'БСБ-банк': float(bsbcourses[4].text),
            'МТБ-Банк': float(mtbankcourses[4].text),
            'Паритетбанк': float(paritetcourses[4].text),
            'РРБ': float(rrbcourses[4].text),
            'Сбербанк': float(sbercourses[4].text),
            'Статусбанк': float(statuscourses[4].text),
          #  'Технобанк': float(technocourses[4].text),
            'Нео Банк Азия': float(btacourses[4].text),
            'БНБ Банк': float(bnbcourses[4].text),
            'Белинвестбанк': float(belinvestcourses[4].text),
            'Белгазпромбанк': float(belgazpromcourses[4].text),
            'Беларусбанк': float(belaruscourses[4].text),
            'Белагропромбанк': float(belagropromcourses[4].text),
            'Банк Решение': float(resheniecourses[4].text),
            'Дабрабыт': float(dabrabytcourses[4].text),
            'ВТБ': float(vtbcourses[4].text),
            'БелВЭБ': float(belvebcourses[4].text),
            'Альфа-Банк': float(alfacourses[4].text),
            'Приорбанк': float(priorcourses[4].text)
            }


        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Минске:</b>\n\nКурсы сдачи €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseur.items(), key=lambda item: item[1], reverse=True)) + "</b>\n\nКурсы покупки €/$ в банках:\n<b>" + '\n'.join(f'{bank}: {rate} USD' for bank, rate in sorted(bankseurgive.items(), key=lambda item: item[1])) + "</b>", parse_mode='html', reply_markup=markup)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)
        
#Евро_Брест  
def eur_1(message):
    if message.text == 'Да✅':
        result = requests.get(url19, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')


        bankseur = {
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
        }
        bankseurgive = {
            'МТБ-Банк': float(mtbankcourses[2].text),
            'Паритетбанк': float(paritetcourses[2].text),
            'РРБ': float(rrbcourses[2].text),
            'Сбербанк': float(sbercourses[2].text),
            'Статусбанк': float(statuscourses[2].text),
            'Технобанк': float(technocourses[2].text),
            'Нео Банк Азия': float(btacourses[2].text),
            'БНБ Банк': float(bnbcourses[2].text),
            'Белинвестбанк': float(belinvestcourses[2].text),
            'Белгазпромбанк': float(belgazpromcourses[2].text),
            'Беларусбанк': float(belaruscourses[2].text),
            'Белагропромбанк': float(belagropromcourses[2].text),
            'Банк Решение': float(resheniecourses[2].text),
            'Дабрабыт': float(dabrabytcourses[2].text),
            'ВТБ': float(vtbcourses[2].text),
            'БелВЭБ': float(belvebcourses[2].text),
            'Альфа-Банк': float(alfacourses[2].text),
            'Приорбанк': float(priorcourses[2].text)
            }

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Бресте:</b>\n\nКурсы сдачи Евро💶 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseur.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Евро💶 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseurgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)

#Евро_Минск
def eur_7(message):
    if message.text == 'Да✅':
        result = requests.get(url20, verify=False).text
        soup = BeautifulSoup(result, "html.parser")
        alfa = soup.find('tr', class_='tr_open_14')
        alfacourses = alfa.find_all('td')
        belveb = soup.find('tr', class_='tr_open_26')
        belvebcourses = belveb.find_all('td')
        vtb = soup.find('tr', class_='tr_open_18')
        vtbcourses = vtb.find_all('td')
        dabrabyt = soup.find('tr', class_='tr_open_20')
        dabrabytcourses = dabrabyt.find_all('td')
        reshenie = soup.find('tr', class_='tr_open_66')
        resheniecourses = reshenie.find_all('td')
        belagroprom = soup.find('tr', class_='tr_open_22')
        belagropromcourses = belagroprom.find_all('td')
        belarus = soup.find('tr', class_='tr_open_24')
        belaruscourses = belarus.find_all('td')
        belgazprom = soup.find('tr', class_='tr_open_28')
        belgazpromcourses = belgazprom.find_all('td')
        belinvest = soup.find('tr', class_='tr_open_30')
        belinvestcourses = belinvest.find_all('td')
        bnb = soup.find('tr', class_='tr_open_32')
        bnbcourses = bnb.find_all('td')
        bsb = soup.find('tr', class_='tr_open_36')
        bsbcourses = bsb.find_all('td')
        bta = soup.find('tr', class_='tr_open_40')
        btacourses = bta.find_all('td')
        mtbank = soup.find('tr', class_='tr_open_52')
        mtbankcourses = mtbank.find_all('td')
        paritet = soup.find('tr', class_='tr_open_54')
        paritetcourses = paritet.find_all('td')
        prior = soup.find('tr', class_='tr_open_56')
        priorcourses = prior.find_all('td')
        rrb = soup.find('tr', class_='tr_open_58')
        rrbcourses = rrb.find_all('td')
        sber = soup.find('tr', class_='tr_open_38')
        sbercourses = sber.find_all('td')
        status = soup.find('tr', class_='tr_open_50')
        statuscourses = status.find_all('td')
        techno = soup.find('tr', class_='tr_open_62')
        technocourses = techno.find_all('td')
        
        bankseur = {
            'БСБ-банк': float(bsbcourses[1].text),
            'МТБ-Банк': float(mtbankcourses[1].text),
            'Паритетбанк': float(paritetcourses[1].text),
            'РРБ': float(rrbcourses[1].text),
            'Сбербанк': float(sbercourses[1].text),
            'Статусбанк': float(statuscourses[1].text),
            'Технобанк': float(technocourses[1].text),
            'Нео Банк Азия': float(btacourses[1].text),
            'БНБ Банк': float(bnbcourses[1].text),
            'Белинвестбанк': float(belinvestcourses[1].text),
            'Белгазпромбанк': float(belgazpromcourses[1].text),
            'Беларусбанк': float(belaruscourses[1].text),
            'Белагропромбанк': float(belagropromcourses[1].text),
            'Банк "Решение"': float(resheniecourses[1].text),
            'Дабрабыт': float(dabrabytcourses[1].text),
            'ВТБ': float(vtbcourses[1].text),
            'БелВЭБ': float(belvebcourses[1].text),
            'Альфа-Банк': float(alfacourses[1].text),
            'Приорбанк': float(priorcourses[1].text)
            }
        bankseurgive = {
            'БСБ-банк': float(bsbcourses[2].text),
            'МТБ-Банк': float(mtbankcourses[2].text),
            'Паритетбанк': float(paritetcourses[2].text),
            'РРБ': float(rrbcourses[2].text),
            'Сбербанк': float(sbercourses[2].text),
            'Статусбанк': float(statuscourses[2].text),
            'Технобанк': float(technocourses[2].text),
            'Нео Банк Азия': float(btacourses[2].text),
            'БНБ Банк': float(bnbcourses[2].text),
            'Белинвестбанк': float(belinvestcourses[2].text),
            'Белгазпромбанк': float(belgazpromcourses[2].text),
            'Беларусбанк': float(belaruscourses[2].text),
            'Белагропромбанк': float(belagropromcourses[2].text),
            'Банк Решение': float(resheniecourses[2].text),
            'Дабрабыт': float(dabrabytcourses[2].text),
            'ВТБ': float(vtbcourses[2].text),
            'БелВЭБ': float(belvebcourses[2].text),
            'Альфа-Банк': float(alfacourses[2].text),
            'Приорбанк': float(priorcourses[2].text)
            }
            
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>В Минске:</b>\n\nКурсы сдачи Евро💶 в банках:\n<b>" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseur.items(), key=lambda x: x[1], reverse=True)) + "</b>\n\nКурсы покупки Евро💶 в банках:<b>\n" + '\n'.join(f'{bank}: {rate} BYN' for bank, rate in sorted(bankseurgive.items(), key=lambda x: x[1])) + "</b>", parse_mode='html', reply_markup=markup)

    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, "<b>Вы вернулись в главное меню</b>🤗", parse_mode='html', reply_markup=markup)




def calculate_gaz_cost(message):
    result = requests.get(url12).text
    soup = BeautifulSoup(result, "html.parser")
    tableprices = soup.find('table')
    allprices = tableprices.find_all("td")
    liters = message.text
    try:
        total_cost = round(float(liters) * float(allprices[21].text), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}м³</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)
    
def calculate_ai92_cost(message):
    result = requests.get(url12).text
    soup = BeautifulSoup(result, "html.parser")
    tableprices = soup.find('table')
    allprices = tableprices.find_all("td")
    liters = message.text
    try:
        total_cost = round(float(liters) * float(allprices[1].text), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}Л</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)

def calculate_ai95_cost(message):
    result = requests.get(url12).text
    soup = BeautifulSoup(result, "html.parser")
    tableprices = soup.find('table')
    allprices = tableprices.find_all("td")
    liters = message.text
    try:
        total_cost = round(float(liters) * float(allprices[6].text), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}Л</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)

def calculate_ai98_cost(message):
    result = requests.get(url12).text
    soup = BeautifulSoup(result, "html.parser")
    tableprices = soup.find('table')
    allprices = tableprices.find_all("td")
    liters = message.text
    try:
        total_cost = round(float(liters) * float(allprices[11].text), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}Л</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)

def calculate_dt_cost(message):
    result = requests.get(url12).text
    soup = BeautifulSoup(result, "html.parser")
    tableprices = soup.find('table')
    allprices = tableprices.find_all("td")
    liters = message.text
    try:
        total_cost = round(float(liters) * float(allprices[16].text), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}Л</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)
        
def calculate_dt_eco_cost(message):
    liters = message.text
    try:
        total_cost = round((float(liters) * 3.58), 2)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.from_user.id, f'За<b> {liters}Л</b> вам нужно будет заплатить ➡️ <b>{total_cost}рублей(рубля)</b>', parse_mode='html', reply_markup=markup)
    except:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        forcars = types.KeyboardButton('Водителям🚘')
        weather =types.KeyboardButton('Погода☁️')
        poddzerhkaproekta = types.KeyboardButton('Другое...')
        exchrates = types.KeyboardButton('Курсы💱')
        visainfo = types.KeyboardButton('Визы🌍')
        Services = types.KeyboardButton('Сервисы⚙️')
        markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
        bot.send_message(message.chat.id, '<b>Это не является числом🙁\n\nВы перешли в главное меню😉</b>', parse_mode='html', reply_markup=markup)
        


   








#Меню: 'Курс Евро к Доллару💲', 'Курс валют НБРБ💵','Курс валют НБРБ💵'....

@bot.message_handler(content_types=['text', 'document', 'audio', 'sticker'])
def website2(message):
    if message.chat.type == 'private':
        if message.text == 'Мировой курс €/$':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--enable-unsafe-swiftshader")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url_usd)
                time.sleep(1.5)
                price_element = driver.find_element(By.CLASS_NAME, "QuoteStrip-lastPrice")
                price = price_element.text.strip()
                driver.quit()
                current_time = datetime.now().time()
                current_date = datetime.now().date()
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton('График курса EUR/USD', url='https://www.profinance.ru/chart/eurusd/', reply_markup=markup))
                bot.delete_message(message.chat.id, wait_message.message_id)
                bot.send_message(message.chat.id, f'<b>Курс EUR/USD по состоянию на {current_date.strftime("%d.%m.%Y")} {current_time.strftime("%H:%M")} ➡️ {price}$</b>', reply_markup=markup, parse_mode='html')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>⚡️Обновления/Новости/Опросы ➡️ @DailyMint_information</b>', reply_markup=markup, parse_mode='html')
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Водителям🚘':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            probkinadarogah = types.KeyboardButton('Пробки🚦')
            borderqueue = types.KeyboardButton('Граница 🇵🇱/🇱🇹/🇱🇻')
            gasprice = types.KeyboardButton('Топливо⛽️')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(borderqueue, probkinadarogah, gasprice, nazad)   
            bot.send_message(message.chat.id, f'<b>Выбери, что нужно узнать🙂</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Курс валют НБРБ🏦':
            try:
                rates = get_exchange_rates()
                message_text = "<b>Курсы НБРБ сегодня:</b>\n\n"
                for currency, (units, rate) in rates.items():
                    message_text += f"{units} {currency} \u2794 {rate} BYN\n"
                    message_text += "\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\u2014\n"
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton('Курсы в банках РБ\ud83c\udde7\ud83c\uddfe', url='https://select.by/kursy-valyut/natsbank-rb'))
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, message_text, reply_markup=markup, parse_mode='html')
            except Exception as e:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
        elif message.text == 'Погода☁️':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            Grodno = types.KeyboardButton('Гродно')
            Minsk = types.KeyboardButton('Минск')
            Brest =types.KeyboardButton('Брест')
            Vitebsk =types.KeyboardButton('Витебск')
            Gomel =types.KeyboardButton('Гомель')
            Mogilev =types.KeyboardButton('Могилёв')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Brest, Vitebsk, Grodno, Gomel, Minsk, Mogilev, nazad)   
            bot.send_message(message.chat.id, f'<b>Выбери город🙂</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Курсы💱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            currency = types.KeyboardButton('Курс валют НБРБ🏦')
            eurusd = types.KeyboardButton('Мировой курс €/$')
            usdbuysell = types.KeyboardButton('Купить/Сдать Доллар США💵')
            eurbuysell = types.KeyboardButton('Купить/Сдать Евро💶')
            eurusd1 = types.KeyboardButton('Конверсия €/$')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(eurusd, currency, usdbuysell, eurbuysell, eurusd1, nazad) 
            bot.send_message(message.chat.id, '<b>Что вас интересует?🤑</b>', parse_mode='html', reply_markup=markup)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Купить/Сдать Евро💶':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            grodnousd =types.KeyboardButton('г.Гродно💶')
            minskusd = types.KeyboardButton('г.Минск💶')
            brestusd = types.KeyboardButton('г.Брест💶')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(grodnousd, minskusd, brestusd, nazad) 
            bot.send_message(message.chat.id, '<b>Выберите город, в котором вы хотите купить/сдать Евро💶</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Конверсия €/$':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            grodnousd =types.KeyboardButton('г.Гродно €/$')
            minskusd = types.KeyboardButton('г.Минск €/$')
            brestusd = types.KeyboardButton('г.Брест €/$')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(grodnousd, minskusd, brestusd, nazad) 
            bot.send_message(message.chat.id, '<b>Выберите город, в котором вы хотите купить/сдать Евро💶</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'г.Минск €/$':
            try:
                result = requests.get(url20, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bsb = soup.find('tr', class_='tr_open_36')
                bsbcourses = bsb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')
            
                bankseur = {
                    'БСБ-банк': float(bsbcourses[3].text),
                    'МТБ-Банк': float(mtbankcourses[3].text),
                    'Паритетбанк': float(paritetcourses[3].text),
                    'РРБ': float(rrbcourses[3].text),
                    'Сбербанк': float(sbercourses[3].text),
                    'Статусбанк': float(statuscourses[3].text),
                    'Технобанк': float(technocourses[3].text),
                    'Нео Банк Азия': float(btacourses[3].text),
                    'БНБ Банк': float(bnbcourses[3].text),
                    'Белинвестбанк': float(belinvestcourses[3].text),
                    'Белгазпромбанк': float(belgazpromcourses[3].text),
                    'Беларусбанк': float(belaruscourses[3].text),
                    'Белагропромбанк': float(belagropromcourses[3].text),
                    'Банк "Решение"': float(resheniecourses[3].text),
                    'Дабрабыт': float(dabrabytcourses[3].text),
                    'ВТБ': float(vtbcourses[3].text),
                    'БелВЭБ': float(belvebcourses[3].text),
                    'Альфа-Банк': float(alfacourses[3].text),
                    'Приорбанк': float(priorcourses[3].text)
                
                }
                bankseurgive = {
                    'БСБ-банк': float(bsbcourses[4].text),
                    'МТБ-Банк': float(mtbankcourses[4].text),
                    'Паритетбанк': float(paritetcourses[4].text),
                    'РРБ': float(rrbcourses[4].text),
                    'Сбербанк': float(sbercourses[4].text),
                    'Статусбанк': float(statuscourses[4].text),
                    'Технобанк': float(technocourses[4].text),
                    'Нео Банк Азия': float(btacourses[4].text),
                    'БНБ Банк': float(bnbcourses[4].text),
                    'Белинвестбанк': float(belinvestcourses[4].text),
                    'Белгазпромбанк': float(belgazpromcourses[4].text),
                    'Беларусбанк': float(belaruscourses[4].text),
                    'Белагропромбанк': float(belagropromcourses[4].text),
                    'Банк Решение': float(resheniecourses[4].text),
                    'Дабрабыт': float(dabrabytcourses[4].text),
                    'ВТБ': float(vtbcourses[4].text),
                    'БелВЭБ': float(belvebcourses[4].text),
                    'Альфа-Банк': float(alfacourses[4].text),
                    'Приорбанк': float(priorcourses[4].text)
                }

            
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Минске: </b> \n\n  Лучший курс покупки €/$ в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} USD</b>\n\n Лучший курс сдачи €/$ в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} USD\n\n\nИсточник: bankibel.by</b>", parse_mode='html')
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eurusd_7)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Брест €/$':
            try:
                result = requests.get(url19, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                bankseur = {
                    'МТБ-Банк': float(mtbankcourses[3].text),
                    'Паритетбанк': float(paritetcourses[3].text),
                    'РРБ': float(rrbcourses[3].text),
                    'Сбербанк': float(sbercourses[3].text),
                    'Статусбанк': float(statuscourses[3].text),
                    'Технобанк': float(technocourses[3].text),
                    'Нео Банк Азия': float(btacourses[3].text),
                    'БНБ Банк': float(bnbcourses[3].text),
                    'Белинвестбанк': float(belinvestcourses[3].text),
                    'Белгазпромбанк': float(belgazpromcourses[3].text),
                    'Беларусбанк': float(belaruscourses[3].text),
                    'Белагропромбанк': float(belagropromcourses[3].text),
                    'Банк "Решение"': float(resheniecourses[3].text),
                    'Дабрабыт': float(dabrabytcourses[3].text),
                    'ВТБ': float(vtbcourses[3].text),
                    'БелВЭБ': float(belvebcourses[3].text),
                    'Альфа-Банк': float(alfacourses[3].text),
                    'Приорбанк': float(priorcourses[3].text)
                }
                bankseurgive = {
                    'МТБ-Банк': float(mtbankcourses[4].text),
                    'Паритетбанк': float(paritetcourses[4].text),
                    'РРБ': float(rrbcourses[4].text),
                    'Сбербанк': float(sbercourses[4].text),
                    'Статусбанк': float(statuscourses[4].text),
                    'Технобанк': float(technocourses[4].text),
                    'Нео Банк Азия': float(btacourses[4].text),
                    'БНБ Банк': float(bnbcourses[4].text),
                    'Белинвестбанк': float(belinvestcourses[4].text),
                    'Белгазпромбанк': float(belgazpromcourses[4].text),
                    'Беларусбанк': float(belaruscourses[4].text),
                    'Белагропромбанк': float(belagropromcourses[4].text),
                    'Банк Решение': float(resheniecourses[4].text),
                    'Дабрабыт': float(dabrabytcourses[4].text),
                    'ВТБ': float(vtbcourses[4].text),
                    'БелВЭБ': float(belvebcourses[4].text),
                    'Альфа-Банк': float(alfacourses[4].text),
                    'Приорбанк': float(priorcourses[4].text)
                }

                
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Бресте: </b> \n\n  Лучший курс покупки €/$ в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} USD</b>\n\n Лучший курс сдачи €/$ в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} USD\n\n\nИсточник: bankibel.by</b>", parse_mode='html')
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eurusd_1)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Гродно €/$':
            try:
                result = requests.get(url18, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                bankseur = {
                    'МТБ-Банк': float(mtbankcourses[3].text),
                    'Паритетбанк': float(paritetcourses[3].text),
                    'РРБ': float(rrbcourses[3].text),
                    'Сбербанк': float(sbercourses[3].text),
                    'Статусбанк': float(statuscourses[3].text),
                    'Технобанк': float(technocourses[3].text),
                    'Нео Банк Азия': float(btacourses[3].text),
                    'БНБ Банк': float(bnbcourses[3].text),
                    'Белинвестбанк': float(belinvestcourses[3].text),
                    'Белгазпромбанк': float(belgazpromcourses[3].text),
                    'Беларусбанк': float(belaruscourses[3].text),
                    'Белагропромбанк': float(belagropromcourses[3].text),
                    'Банк "Решение"': float(resheniecourses[3].text),
                    'Дабрабыт': float(dabrabytcourses[3].text),
                    'ВТБ': float(vtbcourses[3].text),
                    'БелВЭБ': float(belvebcourses[3].text),
                    'Альфа-Банк': float(alfacourses[3].text),
                    'Приорбанк': float(priorcourses[3].text)
                }
                bankseurgive = {
                    'МТБ-Банк': float(mtbankcourses[4].text),
                    'Паритетбанк': float(paritetcourses[4].text),
                    'РРБ': float(rrbcourses[4].text),
                    'Сбербанк': float(sbercourses[4].text),
                    'Статусбанк': float(statuscourses[4].text),
                    'Технобанк': float(technocourses[4].text),
                    'Нео Банк Азия': float(btacourses[4].text),
                    'БНБ Банк': float(bnbcourses[4].text),
                    'Белинвестбанк': float(belinvestcourses[4].text),
                    'Белгазпромбанк': float(belgazpromcourses[4].text),
                    'Беларусбанк': float(belaruscourses[4].text),
                    'Белагропромбанк': float(belagropromcourses[4].text),
                    'Банк Решение': float(resheniecourses[4].text),
                    'Дабрабыт': float(dabrabytcourses[4].text),
                    'ВТБ': float(vtbcourses[4].text),
                    'БелВЭБ': float(belvebcourses[4].text),
                    'Альфа-Банк': float(alfacourses[4].text),
                    'Приорбанк': float(priorcourses[4].text)
                }

                
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Гродно: </b> \n\n  Лучший курс покупки €/$ в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} USD</b>\n\n Лучший курс сдачи €/$ в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} USD\n\n\nИсточник: bankibel.by</b>", parse_mode='html')
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eurusd_4)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Минск💶':
            try:
                result = requests.get(url20, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bsb = soup.find('tr', class_='tr_open_36')
                bsbcourses = bsb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                bankseur = {
                    'БСБ-банк': float(bsbcourses[1].text),
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                }
                bankseurgive = {
                    'БСБ-банк': float(bsbcourses[2].text),
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                    'ВТБ': float(vtbcourses[2].text),
                    'БелВЭБ': float(belvebcourses[2].text),
                    'Альфа-Банк': float(alfacourses[2].text),
                    'Приорбанк': float(priorcourses[2].text)
                }
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Минске: </b> \n\n  Минимальный курс покупки Евро💶 в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи Евро💶 в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN\n\nИсточник: bankibel.by</b>", parse_mode='html', reply_markup=markup)
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eur_7)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Брест💶':
            try:
                result = requests.get(url19, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                bankseur = {
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                }
                bankseurgive = {
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                'ВТБ': float(vtbcourses[2].text),
                'БелВЭБ': float(belvebcourses[2].text),
                'Альфа-Банк': float(alfacourses[2].text),
                'Приорбанк': float(priorcourses[2].text)
                }

                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Бресте: </b> \n\n  Минимальный курс покупки Евро💶 в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи Евро💶 в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN\n\n\nИсточник: bankibel.by</b>", parse_mode='html', reply_markup=markup) 
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eur_1)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Гродно💶':
            try:
                result = requests.get(url18, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                bankseur = {
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                }
                bankseurgive = {
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                    'ВТБ': float(vtbcourses[2].text),
                    'БелВЭБ': float(belvebcourses[2].text),
                    'Альфа-Банк': float(alfacourses[2].text),
                    'Приорбанк': float(priorcourses[2].text)
                }

                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(bankseur.values())
                max_banks1 = [bank for bank, rate in bankseur.items() if rate == max_rate1]
                max_rate2 = min(bankseurgive.values())
                max_banks2 = [bank for bank, rate in bankseurgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Гродно: </b> \n\n  Минимальный курс покупки Евро💶 в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи Евро💶 в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN \n\n\nИсточник: bankibel.by</b>", parse_mode='html', reply_markup=markup)
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=eur_4)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Купить/Сдать Доллар США💵':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            grodnousd =types.KeyboardButton('г.Гродно💲')
            minskusd = types.KeyboardButton('г.Минск💲')
            brestusd = types.KeyboardButton('г.Брест💲')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(grodnousd, minskusd, brestusd, nazad) 
            bot.send_message(message.chat.id, '<b>Выберите город, в котором вы хотите купить/сдать Доллар США💵</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'г.Гродно💲':
            try:
                result = requests.get(url15, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')

                banksusd = {
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                }
                banksusdgive = {
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                    'ВТБ': float(vtbcourses[2].text),
                    'БелВЭБ': float(belvebcourses[2].text),
                    'Альфа-Банк': float(alfacourses[2].text),
                    'Приорбанк': float(priorcourses[2].text)
                
                }
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(banksusd.values())
                max_banks1 = [bank for bank, rate in banksusd.items() if rate == max_rate1]
                max_rate2 = min(banksusdgive.values())
                max_banks2 = [bank for bank, rate in banksusdgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Гродно: </b> \n\n  Минимальный курс покупки доллара в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи доллара в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN\n\n\nИсточник: bankibel.by</b>", parse_mode='html')
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=usd_4)
            except Exception as e:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Минск💲':
            try:
                result = requests.get(url16, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bsb = soup.find('tr', class_='tr_open_36')
                bsbcourses = bsb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')
                
                banksusd = {
                    'БСБ-банк': float(bsbcourses[1].text),
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                    
                }
                banksusdgive = {
                    'БСБ-банк': float(bsbcourses[2].text),
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                'ВТБ': float(vtbcourses[2].text),
                'БелВЭБ': float(belvebcourses[2].text),
                'Альфа-Банк': float(alfacourses[2].text),
                'Приорбанк': float(priorcourses[2].text)
                }

                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(banksusd.values())
                max_banks1 = [bank for bank, rate in banksusd.items() if rate == max_rate1]
                max_rate2 = min(banksusdgive.values())
                max_banks2 = [bank for bank, rate in banksusdgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Минске: </b> \n\n  Минимальный курс покупки доллара в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи доллара в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN\n\n\nИсточник: bankibel.by</b>", parse_mode='html', reply_markup=markup)
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=usd_7)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'г.Брест💲':
            try:
                result = requests.get(url17, verify=False).text
                soup = BeautifulSoup(result, "html.parser")
                alfa = soup.find('tr', class_='tr_open_14')
                alfacourses = alfa.find_all('td')
                belveb = soup.find('tr', class_='tr_open_26')
                belvebcourses = belveb.find_all('td')
                vtb = soup.find('tr', class_='tr_open_18')
                vtbcourses = vtb.find_all('td')
                dabrabyt = soup.find('tr', class_='tr_open_20')
                dabrabytcourses = dabrabyt.find_all('td')
                reshenie = soup.find('tr', class_='tr_open_66')
                resheniecourses = reshenie.find_all('td')
                belagroprom = soup.find('tr', class_='tr_open_22')
                belagropromcourses = belagroprom.find_all('td')
                belarus = soup.find('tr', class_='tr_open_24')
                belaruscourses = belarus.find_all('td')
                belgazprom = soup.find('tr', class_='tr_open_28')
                belgazpromcourses = belgazprom.find_all('td')
                belinvest = soup.find('tr', class_='tr_open_30')
                belinvestcourses = belinvest.find_all('td')
                bnb = soup.find('tr', class_='tr_open_32')
                bnbcourses = bnb.find_all('td')
                bta = soup.find('tr', class_='tr_open_40')
                btacourses = bta.find_all('td')
                mtbank = soup.find('tr', class_='tr_open_52')
                mtbankcourses = mtbank.find_all('td')
                paritet = soup.find('tr', class_='tr_open_54')
                paritetcourses = paritet.find_all('td')
                prior = soup.find('tr', class_='tr_open_56')
                priorcourses = prior.find_all('td')
                rrb = soup.find('tr', class_='tr_open_58')
                rrbcourses = rrb.find_all('td')
                sber = soup.find('tr', class_='tr_open_38')
                sbercourses = sber.find_all('td')
                status = soup.find('tr', class_='tr_open_50')
                statuscourses = status.find_all('td')
                techno = soup.find('tr', class_='tr_open_62')
                technocourses = techno.find_all('td')


                banksusd = {
                    'МТБ-Банк': float(mtbankcourses[1].text),
                    'Паритетбанк': float(paritetcourses[1].text),
                    'РРБ': float(rrbcourses[1].text),
                    'Сбербанк': float(sbercourses[1].text),
                    'Статусбанк': float(statuscourses[1].text),
                    'Технобанк': float(technocourses[1].text),
                    'Нео Банк Азия': float(btacourses[1].text),
                    'БНБ Банк': float(bnbcourses[1].text),
                    'Белинвестбанк': float(belinvestcourses[1].text),
                    'Белгазпромбанк': float(belgazpromcourses[1].text),
                    'Беларусбанк': float(belaruscourses[1].text),
                    'Белагропромбанк': float(belagropromcourses[1].text),
                    'Банк "Решение"': float(resheniecourses[1].text),
                    'Дабрабыт': float(dabrabytcourses[1].text),
                    'ВТБ': float(vtbcourses[1].text),
                    'БелВЭБ': float(belvebcourses[1].text),
                    'Альфа-Банк': float(alfacourses[1].text),
                    'Приорбанк': float(priorcourses[1].text)
                }
                banksusdgive = {
                    'МТБ-Банк': float(mtbankcourses[2].text),
                    'Паритетбанк': float(paritetcourses[2].text),
                    'РРБ': float(rrbcourses[2].text),
                    'Сбербанк': float(sbercourses[2].text),
                    'Статусбанк': float(statuscourses[2].text),
                    'Технобанк': float(technocourses[2].text),
                    'Нео Банк Азия': float(btacourses[2].text),
                    'БНБ Банк': float(bnbcourses[2].text),
                    'Белинвестбанк': float(belinvestcourses[2].text),
                    'Белгазпромбанк': float(belgazpromcourses[2].text),
                    'Беларусбанк': float(belaruscourses[2].text),
                    'Белагропромбанк': float(belagropromcourses[2].text),
                    'Банк Решение': float(resheniecourses[2].text),
                    'Дабрабыт': float(dabrabytcourses[2].text),
                'ВТБ': float(vtbcourses[2].text),
                'БелВЭБ': float(belvebcourses[2].text),
                'Альфа-Банк': float(alfacourses[2].text),
                'Приорбанк': float(priorcourses[2].text)
                }


                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                yes_button = types.KeyboardButton('Да✅')
                no_button = types.KeyboardButton('Нет❌')
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(yes_button, no_button)
                max_rate1 = max(banksusd.values())
                max_banks1 = [bank for bank, rate in banksusd.items() if rate == max_rate1]
                max_rate2 = min(banksusdgive.values())
                max_banks2 = [bank for bank, rate in banksusdgive.items() if rate == max_rate2]
                bot.send_message(message.chat.id, f"<b>В Бресте: </b> \n\n  Минимальный курс покупки доллара в банках:\n<b>{', '.join(max_banks2)} ➡ {max_rate2} BYN</b>\n\n  Максимальный курс сдачи доллара в банках:\n<b>{', '.join(max_banks1)} ➡ {max_rate1} BYN\n\n\nИсточник: bankibel.by</b>", parse_mode='html', reply_markup=markup)
                bot.send_message(message.chat.id, "<b>Хотите узнать курсы валют во всех банках?</b>", reply_markup=keyboard, parse_mode='html')
                bot.register_next_step_handler(message, callback=usd_1)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Минск':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-minske/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url2).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url2_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Минске сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Гродно':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-grodno/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url3).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url3_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Гродно сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Брест':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-breste/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url4).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url4_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Бресте сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Витебск':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-vitebske/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url5).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url5_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Витебске сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Гомель':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-gomele/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url6).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url6_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Гомеле сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except: 
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Могилёв':
            try:
                html_text1 = requests.get('https://weather.rambler.ru/v-mogilyove/tomorrow/').text
                soup = BeautifulSoup(html_text1, 'lxml')
                ad1 = soup.find('div', class_="HhSR GyfK").text
                ad2 = soup.find('span', class_="_VDA jKaD").text
                html_text = requests.get(url7).text
                soup = BeautifulSoup(html_text, 'lxml')
                ad = soup.find('div', class_="MhOk commercial-branding q7is")
                tr1 = ad.find('div', class_="HhSR GyfK").text
                cars1 = ad.find('div', class_='qTgm')
                cars2= cars1.find('p', 'UAaG').text
                html_text1 = requests.get(url7_1).text
                soup = BeautifulSoup(html_text1, 'lxml')
                veter = soup.find('span', class_='VaOz d2qU').text
                voshod = soup.find('div', class_='hjtR rise HbwD NCAm')
                voshod1 = voshod.find('span', class_='VaOz d2qU').text
                zakat = soup.find('div', class_='hjtR set HbwD NCAm')
                zakat1 = zakat.find('span', class_='VaOz d2qU').text
                davlenie = soup.find('div', class_='hjtR pressure HbwD NCAm')
                davlenie1 = davlenie.find('span', class_='VaOz d2qU').text
                noch = soup.find_all('span', class_='Njqa')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>В Могилёве сейчас: {tr1} \n{cars2}\n\n{veter}\n{davlenie1}\n\n🌑Температура ночью: {noch[0].text}\n☀️Температура днём: {noch[2].text}\n\n🌅{voshod1}\n🌇{zakat1}\n\n\n👇👇👇\nПогода на завтра: {ad1}\n{ad2}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Граница 🇵🇱/🇱🇹/🇱🇻':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            vjezd = types.KeyboardButton('Въезд в РБ 🇵🇱/🇱🇹 ➡ 🇧🇾')
            viezd = types.KeyboardButton('Выезд из РБ 🇧🇾 ➡ 🇵🇱/🇱🇹/🇱🇻')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(viezd, vjezd, nazad)
            bot.send_message(message.chat.id, f'<b>Выберите направление🔁</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Въезд в РБ 🇵🇱/🇱🇹 ➡ 🇧🇾':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #kuznica = types.KeyboardButton('❌Кузница🇵🇱❌')
            #bobrowniki = types.KeyboardButton('❌Бобровники🇵🇱❌')
            warsawmost = types.KeyboardButton('Варшавский мост 🇵🇱/🇧🇾')
            #lavorishkes = types.KeyboardButton('❌Лаворишкес🇱🇹 (Котловка)❌')
            Medininkai = types.KeyboardButton('Мядининкай🇱🇹 (Каменный лог)')        
            #shalnichinkaj = types.KeyboardButton('❌Шальчининкай🇱🇹 (Бенякони)❌')
            #raigards = types.KeyboardButton('❌Райгардас🇱🇹 (Привалка)❌')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(warsawmost, Medininkai, nazad)
            bot.send_message(message.chat.id, f'<b>Выбери Пункт Пропуска 🇵🇱/🇱🇹/🇱🇻 </b>', parse_mode='html', reply_markup=markup)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Выезд из РБ 🇧🇾 ➡ 🇵🇱/🇱🇹/🇱🇻':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #Berestovitsa = types.KeyboardButton('❌Берестовица🇵🇱❌')
            Benyakoni = types.KeyboardButton('Бенякони🇱🇹')
            #Bruzgi =types.KeyboardButton('❌Брузги🇵🇱❌')
            #Privalka =types.KeyboardButton('❌Привалка🇱🇹❌')
            Brestmost =types.KeyboardButton('Брест🇵🇱')
            Kozlovichi =types.KeyboardButton('Козловичи🇵🇱')
            Kamenny =types.KeyboardButton('Каменный Лог🇱🇹')
            #Kotlovka =types.KeyboardButton('❌Котловка🇱🇹❌')
            Urbany =types.KeyboardButton('Григоровщина🇱🇻')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Brestmost, Kozlovichi, Benyakoni, Kamenny, Urbany, nazad)
            bot.send_message(message.chat.id, f'<b>Выбери Пункт Пропуска 🇵🇱/🇱🇹/🇱🇻 </b>', parse_mode='html', reply_markup=markup)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Мядининкай🇱🇹 (Каменный лог)':
            try:
                urlhalf = 'https://euroby.info/onlinecam/medininkai/last.jpg?'
                urlhalf2 = str(random.randint(112755916111111111111, 9999999999999999222229999999999999999999999999999999))
                url11 =(urlhalf + urlhalf2)
                urlhalf1 = 'https://euroby.info/onlinecam/klog2/last.jpg?'
                url10 =(urlhalf1 + urlhalf2)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
                bot.send_message(message.chat.id, f'<b>Камера на въезд в РБ (Нейтральная территория)</b>', parse_mode='html')
                bot.send_photo(message.chat.id, photo=(url11))
                bot.send_message(message.chat.id, f'<b>Камера: Расстояние 400 метров от пункта пропуска Мядининкай</b>', parse_mode='html')
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == '❌Райгардас🇱🇹 (Привалка)❌':
            #urlhalf = 'https://euroby.info/onlinecam/raigardo/last.jpg?'
            #urlhalf2 = str(random.randint(112755911161111111, 99999999999999999999999999999999999999999999999))
            #url10 =(urlhalf + urlhalf2)
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == 'Шальчининкай🇱🇹 (Бенякони)':
            try:
                #urlhalf = 'https://euroby.info/onlinecam/salcininku/last.jpg?'
                #urlhalf2 = str(random.randint(112755916111111111, 99999999999999999999999999999999999999999999999))
                #url10 =(urlhalf + urlhalf2)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
                bot.send_message(message.chat.id, '<b>❌Камера на данном пункте пропуска временно не работает❌</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == '❌Лаворишкес🇱🇹 (Котловка)❌':
            #urlhalf = 'https://euroby.info/onlinecam/lavoriskiu/last.jpg?'
            #urlhalf2 = str(random.randint(112755916111111111, 999999999999999999999999999999999999999999999))
            #url10 =(urlhalf + urlhalf2)
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == 'Варшавский мост 🇵🇱/🇧🇾':
            try:
                urlhalf = 'https://euroby.info/onlinecam/terespol/last.jpg?'
                urlhalf2 = str(random.randint(112755916111111111, 9999999999999999999999999999999999999999999999))
                url10 =(urlhalf + urlhalf2)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == '❌Кузница🇵🇱❌':
            #urlhalf = 'https://www.tuda-suda.by/images/borders/kuznica.jpg?'
            #urlhalf2 = str(random.randint(112755916111111111111, 99999999999992222299999999999999999999999999999999))
            #url10 =(urlhalf + urlhalf2)
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == '❌Бобровники🇵🇱❌':
            #urlhalf = 'https://euroby.info/onlinecam/berestovica/last.jpg?'
            #urlhalf2 = str(random.randint(1127559111116111111111, 999999999999222222999999999999999999999999999999999))
            #url10 =(urlhalf + urlhalf2)
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == '❌Берестовица🇵🇱❌':
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html', reply_markup=markup)
        elif message.text == '❌Брузги🇵🇱❌':
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Брест🇵🇱':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                html_text = requests.get(url8).text
                soup = BeautifulSoup(html_text, 'lxml')
                Brestcars = soup.select_one('th:-soup-contains("Брест") + td').text.strip()
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url21)
                driver.refresh()
                time.sleep(1)  
                select_xpath = '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/div[1]/div[1]/select'  # Замените на актуальный XPath
                select_element = driver.find_element(By.XPATH, select_xpath)
                select = Select(select_element)
                select.select_by_value('car')
                time.sleep(1)  
                element = WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit = element.text
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Сейчас на Бресте🇵🇱:\n{Brestcars}🚗\n\n{digit}</b>', parse_mode='html', reply_markup=markup)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Козловичи🇵🇱':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                html_text = requests.get(url8).text
                soup = BeautifulSoup(html_text, 'lxml')
                Brestbigcars = soup.select_one('th:-soup-contains("Козловичи") + td + td').text.strip()
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url25)
                driver.refresh()
                time.sleep(1)  
                element1 = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit1 = element1.text
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Сейчас на Козловичах🇵🇱:\n\n{Brestbigcars}🚚:\n{digit1}</b>', parse_mode='html', reply_markup=markup)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Бенякони🇱🇹':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                html_text = requests.get(url8).text
                soup = BeautifulSoup(html_text, 'lxml')
                Benyakonicars = soup.select_one('th:-soup-contains("Бенякони") + td').text.strip()
                Benyakonibigcars = soup.select_one('th:-soup-contains("Бенякони") + td + td').text.strip()
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url22)
                driver.refresh()
                time.sleep(1) 
                element1 = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit1 = element1.text
                select_xpath = '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/div[1]/div[1]/select'  # Замените на актуальный XPath
                select_element = driver.find_element(By.XPATH, select_xpath)
                select = Select(select_element)
                select.select_by_value('car')
                time.sleep(1)  
                element = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit = element.text
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Сейчас на Беняконях🇱🇹:\n\n{Benyakonicars}🚗:\n{digit}\n\n{Benyakonibigcars}🚚:\n{digit1}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == '❌Котловка🇱🇹❌':
            #html_text = requests.get(url8).text
            #soup = BeautifulSoup(html_text, 'lxml')
            #Kotlovkacars = soup.select_one('th:-soup-contains("Котловка") + td').text.strip()
            #Kotlovkabigcars = soup.select_one('th:-soup-contains("Котловка") + td + td').text.strip()
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_message(message.chat.id, f'<b>Сейчас на Котловке🇱🇹\n{Kotlovkacars}🚗\n{Kotlovkabigcars}🚚</b>', parse_mode='html', reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == 'Каменный Лог🇱🇹':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                html_text = requests.get(url8).text
                soup = BeautifulSoup(html_text, 'lxml')
                Kamennycars = soup.select_one('th:-soup-contains("Каменный Лог") + td').text.strip()
                Kamennybigcars = soup.select_one('th:-soup-contains("Каменный Лог") + td + td').text.strip()
                #ad = soup.find('div', class_="checkpoints-table-res")
                #tr1= ad.find('table', id="checkpointsTable").text
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url23)
                driver.refresh()
                time.sleep(1) 
                element1 = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit1 = element1.text
                select_xpath = '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/div[1]/div[1]/select'  # Замените на актуальный XPath
                select_element = driver.find_element(By.XPATH, select_xpath)
                select = Select(select_element)
                select.select_by_value('car')
                time.sleep(1)  
                element = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit = element.text
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Сейчас на Каменном Логе🇱🇹:\n\n{Kamennycars}🚗:\n{digit}\n\n{Kamennybigcars}🚚:\n{digit1}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Григоровщина🇱🇻':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                html_text = requests.get(url8).text
                soup = BeautifulSoup(html_text, 'lxml')
                urbanycars = soup.select_one('th:-soup-contains("Григоровщина") + td').text.strip()
                urbanybigcars = soup.select_one('th:-soup-contains("Григоровщина") + td + td').text.strip()
                #ad = soup.find('div', class_="checkpoints-table-res")
                #tr1= ad.find('table', id="checkpointsTable").text
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--no-sandbox")
                driver = webdriver.Chrome(options=chrome_options)
                driver.get(url24)
                driver.refresh()
                time.sleep(1) 
                element1 = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit1 = element1.text
                select_xpath = '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/div[1]/div[1]/select'  # Замените на актуальный XPath
                select_element = driver.find_element(By.XPATH, select_xpath)
                select = Select(select_element)
                select.select_by_value('car')
                time.sleep(1)  
                element = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/app-root/div/div/app-zone-detail/div/app-customs-card/div/app-vehicles-table/app-zone-statistics/div/div')))
                digit = element.text
                bot.delete_message(message.chat.id, wait_message.message_id)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, f'<b>Сейчас на Григоровщине🇱🇻:\n\n{urbanycars}🚗:\n{digit}\n\n{urbanybigcars}🚚:\n{digit1}</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == '❌Привалка🇱🇹❌':
            #urlhalf = 'https://euroby.info/onlinecam/privalka/last.jpg?'
            #urlhalf2 = str(random.randint(0, 99999999999999999999999999999999999999999))
            #url10 =(urlhalf + urlhalf2)
            #markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #forcars = types.KeyboardButton('Водителям🚘')
            #weather =types.KeyboardButton('Погода☁️')
            #poddzerhkaproekta = types.KeyboardButton('Другое...')
            #exchrates = types.KeyboardButton('Курсы💱')
            #visainfo = types.KeyboardButton('Визы🌍')
            #Services = types.KeyboardButton('Сервисы⚙️')
            #markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            #bot.send_photo(message.chat.id, photo=(url10), reply_markup=markup)
            bot.send_message(message.chat.id, '<b>❌Данный пункт пропуска закрыт❌</b>', parse_mode='html')
        elif message.text == 'Пробки🚦':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            Grodno1 = types.KeyboardButton('В Гродно')
            Minsk1 = types.KeyboardButton('В Минске')
            Brest1 =types.KeyboardButton('В Бресте')
            Vitebsk1 =types.KeyboardButton('В Витебске')
            Gomel1 =types.KeyboardButton('В Гомеле')
            Mogilev1 =types.KeyboardButton('В Могилёве')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Brest1, Vitebsk1, Grodno1, Gomel1, Minsk1, Mogilev1, nazad)   
            bot.send_message(message.chat.id, f'<b>Выберите город🙂</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'В Гродно':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                a = markup = types.InlineKeyboardMarkup()
                a = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/10274/grodno/probki/?ll=23.847061%2C53.678215&z=13.24'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')   
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://belaruscity.net/probki_hrodno_online.html')
                script = "document.body.style.zoom = '1.4'"
                driver.execute_script(script)
                scroll_right = 300  # Смещение вправо
                scroll_down = 150  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')
                photo1 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Гродно: </b>', parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo1, reply_markup=a)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'В Минске':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                b = markup = types.InlineKeyboardMarkup()
                b = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/157/minsk/probki/?ll=27.558980%2C53.902512&z=12.2'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1600,1050')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://gdetut.by/probki-minsk.html')
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')
                photo2 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Минске: </b>', parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo2, reply_markup=b)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'В Бресте':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                c = markup = types.InlineKeyboardMarkup()
                c = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/153/brest/probki/?ll=23.724741%2C52.094965&z=12.4'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://belaruscity.net/probki_brest_online.html')
                script = "document.body.style.zoom = '1.3'"
                driver.execute_script(script)
                scroll_right = 300  # Смещение вправо
                scroll_down = 150  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')
                photo3 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Бресте: </b>', parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo3, reply_markup=c)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'В Витебске':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                d = markup = types.InlineKeyboardMarkup()
                d = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/154/vitebsk/probki/?ll=30.209702%2C55.175719&z=12.71'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://belaruscity.net/probki_vitebsk_online.html')
                script = "document.body.style.zoom = '1.4'"
                driver.execute_script(script)
                scroll_right = 300  # Смещение вправо
                scroll_down = 150  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')
                photo4 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Витебске: </b>', parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo4, reply_markup=d)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'В Гомеле':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                e = markup = types.InlineKeyboardMarkup()
                e = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/155/gomel/probki/?ll=31.047790%2C52.427638&z=11.86'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://belaruscity.net/probki_homel_online.html')
                script = "document.body.style.zoom = '1.4'"
                driver.execute_script(script)
                scroll_right = 300  # Смещение вправо
                scroll_down = 170  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')      
                photo5 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Гомеле: </b>',parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo5, reply_markup=e)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'В Могилёве':
            try:
                wait_message = bot.send_message(message.chat.id, f'<b>Ожидайте, пожалуйста🕒</b>', parse_mode='html')
                f = markup = types.InlineKeyboardMarkup()
                f = markup.add(types.InlineKeyboardButton('Открыть карту', url='https://yandex.by/maps/158/mogilev/probki/?from=api-maps&ll=30.333333%2C53.900000&origin=jsapi_2_0&z=12'))
                chrome_options = Options()
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--window-size=1920,1080')
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--disable-gpu')
                driver = webdriver.Chrome(options=chrome_options)
                driver.get('https://belaruscity.net/probki_mogilev_online.html')
                script = "document.body.style.zoom = '1.4'"
                driver.execute_script(script)
                scroll_right = 350  # Смещение вправо
                scroll_down = 150  # Смещение вниз
                script_scroll = f"window.scrollBy({scroll_right}, {scroll_down})"
                driver.execute_script(script_scroll)
                time.sleep(1)
                bot.delete_message(message.chat.id, wait_message.message_id)
                driver.save_screenshot('probka.png')
                photo6 = open('probka.png', 'rb')
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Пробки в Могилёве: </b>', parse_mode='html', reply_markup=markup)
                bot.send_photo(message.chat.id, photo=photo6, reply_markup=f)
                driver.quit()
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Топливо⛽️':
            try:
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton('Белоруснефть⛽️', url='https://azs.belorusneft.by/sitebeloil/ru/center/azs/center/fuelandService/price/', reply_markup=markup))
                result = requests.get(url12).text
                soup = BeautifulSoup(result, "html.parser")
                tableprices = soup.find('table')
                allprices = tableprices.find_all("td")
                bot.send_message(message.chat.id, f'<b>Цены на топливо в данный момент такие⛽️</b> \n\nАВТОГАЗ (ПБА) ➡️ <b>{allprices[21].text}</b>\n-----------------------------------\nАИ-92 ➡️ <b>{allprices[1].text}</b>\n-----------------------------------\nАИ-95 ➡️ <b>{allprices[6].text}</b>\n-----------------------------------\nАИ-98 ➡️ <b>{allprices[11].text}</b>\n-----------------------------------\nДТ ➡️ <b>{allprices[16].text}</b>\n-----------------------------------\nДТ-ECO ➡️ <b>3.58</b>', parse_mode='html', reply_markup=markup)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                gaz =types.KeyboardButton('АВТОГАЗ (ПБА)')
                ai92 =types.KeyboardButton('АИ-92')
                ai95 =types.KeyboardButton('АИ-95')
                ai98 =types.KeyboardButton('АИ-98')
                dt =types.KeyboardButton('ДТ')
                dteco =types.KeyboardButton('ДТ-ECO')
                nazad = types.KeyboardButton('На главную ↩')
                markup.add(gaz, ai92, ai95, ai98, dt, dteco, nazad)
                bot.send_message(message.chat.id, '<b>Рассчитать стоимость топлива?👛</b>', parse_mode='html', reply_markup=markup)
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'На главную ↩':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вы перешли в главное меню😊</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'АВТОГАЗ (ПБА)':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_gaz_cost)
        elif message.text == 'АИ-92':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_ai92_cost)
        elif message.text == 'АИ-95':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_ai95_cost)
        elif message.text == 'АИ-98':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_ai98_cost)
        elif message.text == 'ДТ':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_dt_cost)
        elif message.text == 'ДТ-ECO':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Сколько собираемся заливать🧐</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=calculate_dt_eco_cost)
        elif message.text == 'Документы🌍':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            greecevisa = types.KeyboardButton('Греция🇬🇷')
            polandvisa = types.KeyboardButton('Польша🇵🇱')
            italyvisa = types.KeyboardButton('Италия🇮🇹')
            spainvisa = types.KeyboardButton('Испания🇪🇸')
            hungaryvisa = types.KeyboardButton('Венгрия🇭🇺')
            germanyvisa = types.KeyboardButton('Германия🇩🇪')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(polandvisa, greecevisa, italyvisa, spainvisa, germanyvisa, hungaryvisa, nazad)
            bot.send_message(message.chat.id, '<b>Выберите страну назначения🌍</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Германия🇩🇪':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            de1 =types.KeyboardButton('Туризм🇩🇪')
            de2 =types.KeyboardButton('Посещение родственников/друзей🇩🇪')
            de3 = types.KeyboardButton('Деловая поездка🇩🇪')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(de1, de2, de3, nazad)
            bot.send_message(message.chat.id, '<b>Какова цель поездки?🇩🇪</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Туризм🇩🇪':
            try:
                destination = 'Visadocs/Германия_Туризм.pdf'
                url = 'https://minsk.diplo.de/blob/2293402/425a44bcf41a414d298a16d299795813/tourismus-07-20-r-data.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Германию🇩🇪 с целью: Туризм</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Германия_Туризм.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Посещение родственников/друзей🇩🇪':
            try:
                destination = 'Visadocs/Германия_Посещение_родственников_друзей.pdf'
                url = 'https://minsk.diplo.de/blob/2293396/fffee9623fd3fc8fb4a89139fdca56cd/besuch-07-20-r-data.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Германию🇩🇪 с целью: Посещение родственников/друзей</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Германия_Посещение_родственников_друзей.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Деловая поездка🇩🇪':
            try:
                destination = 'Visadocs/Германия_Деловая_поездка.pdf'
                url = 'https://minsk.diplo.de/blob/2293398/aced0abe051b6c478c1a971436042d34/geschaeft-07-20-r-data.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Германию🇩🇪 с целью: Деловая поездка</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Германия_Деловая_поездка.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Испания🇪🇸':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            spain1 =types.KeyboardButton('Туризм🇪🇸')
            spain2 =types.KeyboardButton('Культура, Спорт, Научная деятельность🇪🇸')
            spain3 = types.KeyboardButton('Посещение Родственников/Друзей🇪🇸')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(spain1, spain2, spain3, nazad)
            bot.send_message(message.chat.id, '<b>Какова цель поездки?🇪🇸</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Посещение Родственников/Друзей🇪🇸':
            destination = 'Visadocs/Испания_Посещение_Родственников_Друзей🇪🇸.pdf'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Испанию🇪🇸 с целью: Посещение Родственников/Друзей</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Испания_Посещение_Родственников_Друзей🇪🇸.pdf', 'rb'))
        elif message.text == 'Культура, Спорт, Научная деятельность🇪🇸':
            destination = 'Visadocs/Испания_Культура_Спорт_Научная_деятельность.pdf'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Испанию🇪🇸 с целью: Культура, Спорт, Научная деятельность</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Испания_Культура_Спорт_Научная_деятельность.pdf', 'rb'))
        elif message.text == 'Туризм🇪🇸':
            destination = 'Visadocs/Испания_Туризм.pdf'
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Испанию🇪🇸 с целью: Туризм</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Испания_Туризм.pdf', 'rb'))
        elif message.text == 'Венгрия🇭🇺':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            Hungary1 =types.KeyboardButton('Туризм🇭🇺')
            Hungary2 =types.KeyboardButton('Деловая/Рабочая Поездка🇭🇺')
            Hungary3 = types.KeyboardButton('Посещение родственников/Друзей🇭🇺')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Hungary1, Hungary2, Hungary3, nazad)
            bot.send_message(message.chat.id, '<b>Какова цель поездки?🇭🇺</b>', parse_mode='html', reply_markup=markup)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'❗️РЕКЛАМА❗️\n\n{reklama}', parse_mode='html')
        elif message.text == 'Туризм🇭🇺':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Венгрию🇭🇺 с целью: Туризм</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Венгрия_Туризм.pdf', 'rb'))
        elif message.text == 'Деловая/Рабочая Поездка🇭🇺':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Венгрию🇭🇺 с целью: Деловая/Рабочая Поездка</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Венгрия_Деловая_Рабочая_поездка.pdf', 'rb'))
        elif message.text == 'Посещение родственников/Друзей🇭🇺':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Венгрию🇭🇺 с целью: Посещение родственников/Друзей</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Венгрия_Посещение_Родственников_Друзей.pdf', 'rb'))
        elif message.text == 'Италия🇮🇹':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            Italy1 =types.KeyboardButton('Деловая виза🇮🇹')
            Italy2 =types.KeyboardButton('Туризм🇮🇹')
            Italy3 = types.KeyboardButton('Для родственников граждан ЕС🇮🇹')
            Italy4 = types.KeyboardButton('Учебная виза🇮🇹')
            Italy5 = types.KeyboardButton('Для участия в спортивных мероприятиях🇮🇹')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Italy1, Italy2, Italy3, Italy4, Italy5, nazad)
            bot.send_message(message.chat.id, '<b>Какова цель поездки?🇮🇹</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Для участия в спортивных мероприятиях🇮🇹':
            try:
                destination = 'Visadocs/Италия_Для участия в спортивных мероприятиях.pdf'
                url = 'https://static.tlscontact.com/media/by/tlscontact_documents_list_by_ru_sport_visa.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Италию🇮🇹 с целью: Для участия в спортивных мероприятиях</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Италия_Для участия в спортивных мероприятиях.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Учебная виза🇮🇹':
            try:
                destination = 'Visadocs/Италия_Учебная.pdf'
                url = 'https://static.tlscontact.com/media/by/tlscontact_documents_list_by_ru_study.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Италию🇮🇹 с целью: Учебная виза</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Италия_Учебная.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Для родственников граждан ЕС🇮🇹':
            try:
                destination = 'Visadocs/Италия_Для родственников граждан ЕС.pdf'
                url = 'https://static.tlscontact.com/media/by/tlscontact_documents_list_by_ru_tourist_eu.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Италию🇮🇹 с целью: Для родственников граждан ЕС</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Италия_Для родственников граждан ЕС.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Туризм🇮🇹':
            try:
                destination = 'Visadocs/Италия_Туризм.pdf'
                url = 'https://static.tlscontact.com/media/by/tlscontact_documents_list_by_ru_tourism.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Италию🇮🇹 с целью: Туризм</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Италия_Туризм.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Деловая виза🇮🇹':
            try:
                destination = 'Visadocs/Италия_Деловая.pdf'
                url = 'https://static.tlscontact.com/media/by/tlscontact_documents_list_by_ru_business.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Италию🇮🇹 с целью: Деловая виза</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Италия_Деловая.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Польша🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            polska1 =types.KeyboardButton('Туризм/Прочие частные визиты🇵🇱')
            polska2 =types.KeyboardButton('Деловая/Рабочая Поездка🇵🇱')
            polska3 = types.KeyboardButton('Образовательные/Культурные/Научные/Творческие мероприятия🇵🇱')
            polska4 = types.KeyboardButton('Посещение близких родственников/Членов семьи/Друзей🇵🇱')
            polska5 = types.KeyboardButton('Официальные делегации🇵🇱')
            polska6 = types.KeyboardButton('Национальная Виза (Visa-D)🇵🇱')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(polska1, polska2, polska3, polska4, polska5, polska6, nazad)
            bot.send_message(message.chat.id, '<b>Какова цель поездки?🇵🇱</b>', parse_mode='html', reply_markup=markup)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Туризм/Прочие частные визиты🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱 с целью: Туризм/Прочие частные визиты</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Туризм_Прочие_Частные_Визиты.pdf', 'rb'))
        elif message.text == 'Деловая/Рабочая Поездка🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱 с целью: Деловая/Рабочая Поездка</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Деловая_Рабочая_Поездка.pdf', 'rb'))
        elif message.text == 'Образовательные/Культурные/Научные/Творческие мероприятия🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱 с целью: Образовательные/Культурные/Научные/Творческие мероприятия</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Образовательные_Культурные_Научные_Творческие_Мероприятия.pdf', 'rb'))
        elif message.text == 'Посещение близких родственников/Членов семьи/Друзей🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱 с целью: Посещение близких родственников/Членов семьи/Друзей</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Посещение_Близких_Родственников_Членов_Семьи_или_Друзей.pdf', 'rb'))
        elif message.text == 'Официальные делегации🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱 с целью: Официальные делегации</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Официальные_Делегации.pdf', 'rb'))
        elif message.text == 'Национальная Виза (Visa-D)🇵🇱':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в Польшу🇵🇱: Национальная Виза (Visa-D)</b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
            bot.send_document(message.chat.id, open('Visadocs/Польша_Национальная_Виза_D.pdf', 'rb'))
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Греция🇬🇷':
            try:
                destination = 'Visadocs/Документы в ВЦ Греции.pdf'
                url = 'https://by-gr.gvcworld.eu/sites/default/files/paragraph/files/by_required_documents_012024_ru.pdf'
                urllib.request.urlretrieve(url, destination)
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, '<b>Вот список документов для подачи визового заявления в  Грецию🇬🇷 </b>\n\n<b>Это обязательный список документов, ВЦ и Консульство уполномочено запросить дополнительные документы</b>', parse_mode='html', reply_markup=markup)
                bot.send_document(message.chat.id, open('Visadocs/Документы в ВЦ Греции.pdf', 'rb'))
            except:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                forcars = types.KeyboardButton('Водителям🚘')
                weather =types.KeyboardButton('Погода☁️')
                poddzerhkaproekta = types.KeyboardButton('Другое...')
                exchrates = types.KeyboardButton('Курсы💱')
                visainfo = types.KeyboardButton('Визы🌍')
                Services = types.KeyboardButton('Сервисы⚙️')
                markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
                bot.send_message(message.chat.id, "❌<b>К сожалению, произошла ошибка.</b>\n\nПожалуйста, сообщите в техническую поддержку, чтобы мы могли решить проблему.\n\nНажмите <b>«Другое...» → «Свяжитесь с нами»</b> для связи с нами.\n\nСпасибо за понимание! 🙏", reply_markup=markup, parse_mode="html")
                print(f"Ошибка: {e}")  # Для логирования ошибки в консоли
        elif message.text == 'Другое...':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            social = types.KeyboardButton('Социальные сети👥')
            adversting =types.KeyboardButton('Сотрудничество⚡')
            support = types.KeyboardButton('Поддержка проекта💸')
            techsupport = types.KeyboardButton('Свяжитесь с нами💬')
            reviews = types.KeyboardButton('Оставить отзыв✏️')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(social, adversting, support, techsupport, reviews, nazad)
            bot.send_message(message.chat.id, '<b>Выбери нужную категорию😉</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Оставить отзыв✏️':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Напишите свой отзыв одним сообщением и отправьте мне его, я сделаю его анонимным и перешлю создателю :)</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=review_write)
        elif message.text == 'Социальные сети👥':
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton('Instagram', url='https://www.instagram.com/minty_news/', reply_markup=markup))
            markup.add(types.InlineKeyboardButton('TikTok', url='https://www.tiktok.com/@minty_bot_by/', reply_markup=markup))
            markup1 = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup1.add(exchrates, forcars, weather, Services,visainfo, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Социальные сети Minty</b>', parse_mode='html', reply_markup=markup)
            bot.send_message(message.chat.id, '<b>Также не забывайте про новостной канал Minty ➡️ @DailyMint_information</b>', parse_mode='html', reply_markup=markup1)
        elif message.text == 'Сотрудничество⚡':
            markup1 = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup1.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>По вопросам Сотрудничества/Рекламы писать сюда:\nmintybot@yandex.by\n\nИли писать в тех.поддержку: "Другое..." - "Свяжитесь с нами💬"</b>', parse_mode='html', reply_markup=markup1)
        elif message.text == 'Поддержка проекта💸':
            markup1 = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup1.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Если у вас есть желание и возможность поддержать Minty, то вы можете сделать это через ЕРИП, выберите:\n\nБанковские, Финансовые услуги - Банки, НКФО - БНБ-Банк - Пополнение карты\n\nРеквизиты: <code>3001919330003903/6622</code></b>', parse_mode='html', reply_markup=markup1)
        elif message.text == 'Свяжитесь с нами💬':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, '<b>Опишите пожалуйста ваш вопрос или проблему детально!\n\nЕсли нажали случайно, нажмите - На главную ↩</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=tech_support)
        elif message.text == 'НайсПрайс🏷️':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            search = types.KeyboardButton('Поиск по названию🔍')
            ean13 = types.KeyboardButton('Поиск по штрихкоду (EAN-13)🔍')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(search, ean13, nazad)
            bot.send_message(message.chat.id, 'Добро пожаловать в НайсПрайс!🏷️\nЗдесь вы можете узнать цены в магазинах на ваш товар и найти самое выгодное предложение!🤑\n\n<b>Выберите метод поиска товара🔍</b>\n\n<b><i>❗️Товары 18+ искать нельзя! Позаботьтесь о своём здоровье!</i></b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=NicePrice_prepare)
        elif message.text == 'Визы🌍':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            links = types.KeyboardButton('Где записаться❓')
            documentsschengen = types.KeyboardButton('Документы🌍')
            forms = types.KeyboardButton('Анкеты📄')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(links, documentsschengen, forms, nazad)
            bot.send_message(message.chat.id, '<b>Выберите, что хотите сделать:\n\n-Узнать где записаться на визу❓\n-Узнать документы для получения визы🌍\n-Получить анкету для визы📄</b>', parse_mode='html', reply_markup=markup) 
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Где записаться❓':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Записаться на визу вы можете напрямую через КОНСУЛЬСТВО или через ВИЗОВЫЙ ЦЕНТР\n\n</b>', parse_mode='html', reply_markup=markup)
            markup1 = types.InlineKeyboardMarkup()
            markup1.add(types.InlineKeyboardButton('Греция🇬🇷', url='https://by-gr-services.gvcworld.eu/', reply_markup=markup1))
            markup1.add(types.InlineKeyboardButton('Польша🇵🇱', url='https://visa.vfsglobal.com/blr/ru/pol/login', reply_markup=markup1))
            markup1.add(types.InlineKeyboardButton('Италия🇮🇹', url='https://it.tlscontact.com/by/msq/index.php', reply_markup=markup1))
            markup1.add(types.InlineKeyboardButton('Испания🇪🇸', url='https://belarus.blsspainglobal.com/Global/account/login', reply_markup=markup1))
            markup1.add(types.InlineKeyboardButton('Венгрия🇭🇺', url='https://visa.vfsglobal.com/blr/ru/hun/login', reply_markup=markup1))
            markup1.add(types.InlineKeyboardButton('Германия🇩🇪', url='https://service2.diplo.de/rktermin/extern/choose_realmList.do?locationCode=mins&request_locale=ru', reply_markup=markup1))
            bot.send_message(message.chat.id, '<b>⬇️Ссылки, где вы можете это сделать⬇️</b>', parse_mode='html', reply_markup=markup1)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Анкеты📄':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            greeceanketa = types.KeyboardButton('🇬🇷Греция🇬🇷')
            polandanketa = types.KeyboardButton('🇵🇱Польша🇵🇱')
            italyanketa = types.KeyboardButton('🇮🇹Италия🇮🇹')
            spainanketa = types.KeyboardButton('🇪🇸Испания🇪🇸')
            hungaryanketa = types.KeyboardButton('🇭🇺Венгрия🇭🇺')
            germanyanketa = types.KeyboardButton('🇩🇪Германия🇩🇪')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(greeceanketa, polandanketa, italyanketa, germanyanketa, spainanketa, hungaryanketa, nazad)
            bot.send_message(message.chat.id, '<b>Выберите нужную тебе страну для анкеты на визу📄</b>', parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, callback=forms_send)
            a = random.randint(0, 12)
            if a == 1:
                bot.send_message(message.chat.id, f'<b>❗️РЕКЛАМА❗️</b>\n\n{reklama}', parse_mode='html')
        elif message.text == 'Сервисы⚙️':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            Niceprice = telebot.types.KeyboardButton('НайсПрайс🏷️')
            Trackpackage = telebot.types.KeyboardButton('Радар ЗО🇵🇱🚗')
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(Niceprice, Trackpackage, nazad)
            bot.send_message(message.chat.id, '<b>Привет! Выбери нужный сервис\n\n· НайсПрайс - поиск дешевых цен на товары\n· Радар ЗО - отслеживание очереди на ПП "Брест-Тересполь"</b>', parse_mode='html', reply_markup=markup)
        elif message.text == 'Радар ЗО🇵🇱🚗':
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            nazad = types.KeyboardButton('На главную ↩')
            markup.add(nazad)
            bot.send_message(message.chat.id, "<i>Внимание! Функция находится в тестовом режиме, при обнаружении ошибок, просьба обратиться в тех.поддержку.</i>\n\n<b>❗Внимание - номер машины писать только латинскими буквами в формате 0000MP1</b>\n\nВведите номер машины:", parse_mode='html', reply_markup=markup)
            bot.register_next_step_handler(message, process_car_number)
        else:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            forcars = types.KeyboardButton('Водителям🚘')
            weather =types.KeyboardButton('Погода☁️')
            poddzerhkaproekta = types.KeyboardButton('Другое...')
            exchrates = types.KeyboardButton('Курсы💱')
            visainfo = types.KeyboardButton('Визы🌍')
            Services = types.KeyboardButton('Сервисы⚙️')
            markup.add(exchrates, forcars, visainfo, weather, Services, poddzerhkaproekta)
            bot.send_message(message.chat.id, '<b>Я не понял вас🙁\nВыберите в меню нужную вам функцию😉</b>', parse_mode='html', reply_markup=markup)




#штука_чтобы_бот_не_заглох  
while True:
    try:
        bot.polling(none_stop=True)

    except Exception as e:
        logging.exception(e)
        time.sleep(5)



