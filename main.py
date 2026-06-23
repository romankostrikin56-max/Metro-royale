import telebot
import random
from telebot import types

TOKEN = "8054737753:AAH5TCqO5hyK9W0760Q8Kb8TEFYRT9EnHHw"  # 🚨 Замените на токен от @BotFather
bot = telebot.TeleBot(TOKEN)

# Ссылки на медиа-ресурсы для атмосферы Metro Royale
MARKET_IMAGE = "https://ytimg.com"
BOSS_IMAGE = "https://githubusercontent.com"

players = {}

def get_player(user_id, name):
    if user_id not in players:
        players[user_id] = {
            "name": name,
            "money": 300000,       # Даем хороший стартовый капитал для тестов
            "inventory": ["M416 (Обычная)"],
            "armor": 1,
            "weapon": "M416 (Обычная)",
            "weapon_power": 50,    # Сила базового оружия для расчета урона боссам
            "filters": 5,
            "medkits": 5,
            "grenades": 0,
            "molotovs": 0,
            "radiation": 0,
            "raids_count": 0,
            "level": 1,
            "exp": 0,
            "butterfly_knives": 0  # Кол-во ножей-бабочек
        }
    return players[user_id]

# Функция добавления опыта и повышения уровня
def add_exp(player, amount, user_id):
    player["exp"] += amount
    exp_needed = player["level"] * 100
    if player["exp"] >= exp_needed:
        player["exp"] -= exp_needed
        player["level"] += 1
        bot.send_message(user_id, f"🆙 **ПОВЫШЕНИЕ УРОВНЯ!** Вы достигли **{player['level']} уровня**!")

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("👤 Профиль и Убежище", "🚇 Вылазка на Карты")
    markup.row("🛒 Черный Рынок", "🧪 Инвентарь и Медицина")
    markup.row("🎰 Кейс Бабочка (5%)", "🎁 Подарить Бабочку")
    return markup

@bot.message_handler(commands=['start'])
def start_game(message):
    user_id = message.from_user.id
    player = get_player(user_id, message.from_user.first_name)
    welcome = (
        f"☢️ **Глобальное обновление Metro Royale!**\n\n"
        f"Привет, {player['name']}. Твоя база модернизирована.\n"
        f"Доступны новые карты, боссы, пушки Высшего качества и секретный нож-бабочка!"
    )
    bot.send_message(user_id, welcome, parse_mode="Markdown", reply_markup=main_menu())

@bot.message_handler(func=lambda message: True)
def game_logic(message):
    user_id = message.from_user.id
    player = get_player(user_id, message.from_user.first_name)

    # --- 👤 ЭКРАН ПРОФИЛЯ ---
    if message.text == "👤 Профиль и Убежище":
        inv_str = ", ".join(player["inventory"]) if player["inventory"] else "Пусто"
        buff = "⚔️ Нож-бабочка Активен (Убийство босса с 3 ударов!)" if player["butterfly_knives"] > 0 else "❌ Баффы ближнего боя отсутствуют"
        exp_needed = player["level"] * 100
        
        profile_text = (
            f"📋 **ДАННЫЕ НАЕМНИКА:**\n"
            f"👤 Позывной: {player['name']}\n"
            f"🎖 Уровень: **{player['level']}** [{player['exp']}/{exp_needed} XP]\n"
            f"💰 Сбережения: {player['money']:,} метро-баксов\n"
            f"🛡 Экипировка: Броня {player['armor']}-го уровня\n"
            f"🔫 Оружие: {player['weapon']} (Сила: {player['weapon_power']})\n\n"
            f"🔥 **ЭФФЕКТЫ:**\n{buff}\n\n"
            f"🎒 **СКЛАД ДУБЛИКАТОВ И ЛУТА:**\n"
            f"🦋 Ножей-бабочек в наличии: {player['butterfly_knives']} шт.\n"
            f"📦 Хабар: {inv_str}"
        )
        bot.send_message(user_id, profile_text, parse_mode="Markdown")

    # --- 🚇 ВЫБОР КАРТ (2, 3, 7) ---
    elif message.text == "🚇 Вылазка на Карты":
        if player["radiation"] >= 80:
            bot.send_message(user_id, "❌ Вы слишком заражены радиацией! Примите аптечку.")
            return

        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🗺 Карта №2: Заброшенные депо (Нормально)", callback_data="map_2"))
        markup.add(types.InlineKeyboardButton("☢️ Карта №3: Военная лаборатория (Радиация)", callback_data="map_3"))
        markup.add(types.InlineKeyboardButton("☣️ Карта №7: Эпицентр ЧАЭС (Смертельная Радиация)", callback_data="map_7"))
        
        bot.send_message(user_id, "📡 Выберите сектор боевой операции:", reply_markup=markup)

    # --- 🛒 ЧЕРНЫЙ РЫНОК ---
    elif message.text == "🛒 Черный Рынок":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🛡️ Броня (Класс 3-6)", callback_data="cat_armor"))
        markup.add(types.InlineKeyboardButton("🔫 Снайперские пушки Mk14", callback_data="cat_mk14"))
        markup.add(types.InlineKeyboardButton("💥 Пулеметы МГ3", callback_data="cat_mg3"))
        markup.add(types.InlineKeyboardButton("💣 Гранаты и Молотов", callback_data="cat_throw"))
        markup.add(types.InlineKeyboardButton("💰 Сдать хабар скупщику", callback_data="market_sell"))
        
        market_text = "🏪 **Черный Рынок**: Выберите категорию товаров боевого назначения:"
        bot.send_photo(user_id, MARKET_IMAGE, caption=market_text, reply_markup=markup)

    # --- 🧪 ИНВЕНТАРЬ И РАСХОДНИКИ ---
    elif message.text == "🧪 Инвентарь и Медицина":
        status = f"Фильтры: {player['filters']} шт. | Аптечки: {player['medkits']} шт.\n💥 Гранаты: {player['grenades']} шт. | 🔥 Молотов: {player['molotovs']} шт.\n☢️ Радиация: {player['radiation']}%"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("💉 Вколоть Аптечку (-40% Рад.)", callback_data="use_medkit"))
        bot.send_message(user_id, f"🎒 **ВАШИ КАРМАННЫЕ ПРИПАСЫ:**\n\n{status}", reply_markup=markup)

    # --- 🎰 МИНИ-ИГРА (Шанс 5%) ---
    elif message.text == "🎰 Кейс Бабочка (5%)":
        cost = 35000
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(f"🎲 Испытать удачу ({cost:,} Б)", callback_data="spin_butterfly"))
        bot.send_message(user_id, f"🎰 **Секретный кейс от Меченого**\n\nСтоимость прокрута: {cost:,} метро-баксов.\n🔥 Главный приз: легендарный **Нож-бабочка** (Шанс: **5%**).\n*Эффект: позволяет гарантированно забить любого Босса всего за 3 удара!*", reply_markup=markup)

    # --- 🎁 СИСТЕМА ПОДАРКОВ ---
    elif message.text == "🎁 Подарить Бабочку":
        if player["butterfly_knives"] <= 1:
            bot.send_message(user_id, "❌ У вас должен быть хотя бы один **дубликат** ножа-бабочки (всего больше 1 шт.), чтобы сделать подарок!")
            return
        bot.send_message(user_id, "🎁 Чтобы подарить дубликат ножа, отправьте мне сообщение в формате:\n`Подарок ИД_ИГРОКА`\n*(Узнать свой ИД получатель может, переслав любое сообщение боту `@userinfobot`)*", parse_mode="Markdown")

# --- ЛОГИКА ТЕКСТОВЫХ КОМАНД ПОДАРКА ---
@bot.message_handler(func=lambda message: message.text.startswith("Подарок "))
def gift_system(message):
    user_id = message.from_user.id
    player = get_player(user_id, message.from_user.first_name)
    
    if player["butterfly_knives"] <= 1:
        bot.send_message(user_id, "❌ У вас нет лишних дубликатов для подарка.")
        return
        
    try:
        target_id = int(message.text.split()[1])
        if target_id == user_id:
            bot.send_message(user_id, "❌ Нельзя дарить подарок самому себе!")
            return
            
        target_player = get_player(target_id, "Счастливчик")
        
        # Передаем нож
        player["butterfly_knives"] -= 1
        target_player["butterfly_knives"] += 1
        
        bot.send_message(user_id, f"✅ Вы успешно подарили дубликат ножа-бабочки игроку с ID `{target_id}`!", parse_mode="Markdown")
        try:
            bot.send_message(target_id, f"🎁 Игрок {player['name']} подарил вам легендарный **Нож-бабочка**! Проверьте профиль.", parse_mode="Markdown")
        except Exception:
            pass
    except Exception:
        bot.send_message(user_id, "❌ Неверный формат! Пишите строго: `Подарок 123456789`")

# --- ОБРАБОТКА ВСЕХ КНОПОК И ПОДМЕНЮ ---
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    player = get_player(user_id, call.from_user.first_name)
    
    # --- КАТЕГОРИИ РЫНКА ---
    if call.data == "cat_armor":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Броня 3 ур. (20k Б)", callback_data="buy_a_3"), types.InlineKeyboardButton("Броня 4 ур. (45k Б)", callback_data="buy_a_4"))
        markup.add(types.InlineKeyboardButton("Броня 5 ур. (80k Б)", callback_data="buy_a_5"), types.InlineKeyboardButton("Броня 6 ур. (150k Б)", callback_data="buy_a_6"))
        markup.add(types.InlineKeyboardButton("⬅️ В корзину", callback_data="back_market"))
        bot.edit_message_caption("🛡️ **Выбор защитных жилетов и шлемов 3-6 уровней:**", user_id, call.message.message_id, reply_markup=markup)

    elif call.data == "cat_mk14":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Mk14 Улучшенная (60,000 Б)", callback_data="buy_w_mk_ul"))
        markup.add(types.InlineKeyboardButton("Mk14 Высшего Качества (140,000 Б)", callback_data="buy_w_mk_vk"))
        markup.add(types.InlineKeyboardButton("⬅️ В корзину", callback_data="back_market"))
        bot.edit_message_caption("🔫 **Автоматические снайперские винтовки Mk14:**", user_id, call.message.message_id, reply_markup=markup)

    elif call.data == "cat_mg3":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("МГ3 Улучшенная (75,000 Б)", callback_data="buy_w_mg_ul"))
        markup.add(types.InlineKeyboardButton("МГ3 Высшего Качества (165,000 Б)", callback_data="buy_w_mg_vk"))
        markup.add(types.InlineKeyboardButton("⬅️ В корзину", callback_data="back_market"))
        bot.edit_message_caption("💥 **Тяжелые пулеметы МГ3 для подавления боссов:**", user_id, call.message.message_id, reply_markup=markup)

    elif call.data == "cat_throw":
        markup = types.InlineKeyboardMarkup()
          
