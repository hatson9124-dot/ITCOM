from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardButton, \
    InlineKeyboardMarkup, Bot
from telegram.ext import ContextTypes, ConversationHandler
import db
from config import ADMIN_IDS, BOT_TOKEN

# Состояния диалога
CITY, CONTACT, PRODUCT = range(3)


def get_main_keyboard():
    """Главное меню с 3 кнопками"""
    keyboard = [
        [KeyboardButton("🏠 Старт")],
        [KeyboardButton("📞 Контакты")],
        [KeyboardButton("✉️ Написать менеджеру")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветствие с главным меню"""
    context.user_data.clear()
    await update.message.reply_text(
        "👋 **Здравствуйте!**\n\n"
        "🏥 **ITCOM** — технические средства реабилитации\n"
        "Мы помогаем людям с ограниченными возможностями и их близким.\n\n"
        "✅ **Что мы предлагаем:**\n"
        "• Инвалидные коляски\n"
        "• Медицинские кровати\n"
        "• Подъёмники\n"
        "• Моющие аппараты\n\n"
        "💳 **Принимаем оплату сертификатом СФР**\n\n"
        "👇 **Используйте кнопки ниже для навигации**",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )


async def start_questionnaire(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начинает опросник"""
    context.user_data['in_conversation'] = True
    await update.message.reply_text(
        "📝 **Заполните заявку**\n"
        "Наш менеджер свяжется с вами и поможет подобрать технику.\n\n"
        "📍 **В каком городе вы находитесь?**\n"
        "*(Напишите название города)*",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return CITY


async def city_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получили город — просим контакт"""
    user_city = update.message.text.strip()

    if user_city in ["🏠 Старт", "📞 Контакты", "✉️ Написать менеджеру", "🏠 Главное меню"]:
        await update.message.reply_text(
            "⚠️ **Сейчас идёт заполнение заявки.**\n\n"
            "Пожалуйста, введите город, контакт или товар.\n"
            "Или нажмите /cancel для отмены.",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return CITY

    if len(user_city) < 2:
        await update.message.reply_text(
            "❌ **Название города слишком короткое.**\n\n"
            "Пожалуйста, введите полное название города.\n"
            "*(Например: Москва, Санкт-Петербург, Екатеринбург)*",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return CITY

    context.user_data['city'] = user_city
    await update.message.reply_text(
        f"✅ **Город:** {user_city}\n\n"
        "📧 **Оставьте ваш номер телефона или email**\n"
        "*(Напишите что угодно — мы свяжемся с вами)*",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return CONTACT


async def contact_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получили контакт — спрашиваем про товар (БЕЗ ПРОВЕРКИ)"""
    user_contact = update.message.text.strip()

    if user_contact in ["🏠 Старт", "📞 Контакты", "✉️ Написать менеджеру", "🏠 Главное меню"]:
        await update.message.reply_text(
            "⚠️ **Сейчас идёт заполнение заявки.**\n\n"
            "Пожалуйста, введите контакт или товар.\n"
            "Или нажмите /cancel для отмены.",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return CONTACT

    context.user_data['contact'] = user_contact
    await update.message.reply_text(
        f"✅ **Контакт:** {user_contact}\n\n"
        "🛒 **Какой товар вас интересует?**\n"
        "*(Например: инвалидная коляска, медицинская кровать, подъёмник)*",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return PRODUCT


async def notify_managers(user_id, username, city, contact, product):
    """Отправляет уведомление всем менеджерам (БЕЗ Markdown)"""
    message = (
        "📩 НОВАЯ ЗАЯВКА!\n\n"
        f"👤 Пользователь: @{username} (ID: {user_id})\n"
        f"📍 Город: {city}\n"
        f"📧 Контакт: {contact}\n"
        f"🛒 Товар: {product}\n\n"
        "📋 Для просмотра всех заявок используйте /leads"
    )

    bot = Bot(token=BOT_TOKEN)
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=message
                # parse_mode убрали!
            )
            print(f"✅ Уведомление отправлено менеджеру {admin_id}")
        except Exception as e:
            print(f"❌ Не удалось отправить менеджеру {admin_id}: {e}")


async def product_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получили товар — сохраняем заявку и отправляем уведомление"""
    user_product = update.message.text.strip()

    if user_product in ["🏠 Старт", "📞 Контакты", "✉️ Написать менеджеру", "🏠 Главное меню"]:
        await update.message.reply_text(
            "⚠️ **Сейчас идёт заполнение заявки.**\n\n"
            "Пожалуйста, введите название товара.\n"
            "Или нажмите /cancel для отмены.",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return PRODUCT

    if len(user_product) < 3:
        await update.message.reply_text(
            "❌ **Название товара слишком короткое.**\n\n"
            "Пожалуйста, укажите полное название товара.\n"
            "*(Например: инвалидная коляска, медицинская кровать)*",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return PRODUCT

    user_id = update.effective_user.id
    username = update.effective_user.username or "Без username"
    city = context.user_data.get('city', 'Не указан')
    contact = context.user_data.get('contact', 'Не указан')

    # Сохраняем заявку
    db.save_lead(user_id, username, city, contact, user_product)
    context.user_data['in_conversation'] = False

    # Отправляем уведомление менеджерам
    await notify_managers(user_id, username, city, contact, user_product)

    # Ответ клиенту
    await update.message.reply_text(
        "✅ **Заявка принята!**\n\n"
        "📋 **Ваши данные:**\n"
        f"📍 Город: {city}\n"
        f"📧 Контакт: {contact}\n"
        f"🛒 Товар: {user_product}\n\n"
        "📞 **Наш менеджер свяжется с вами** в ближайшее время.\n\n"
        "💡 Используйте кнопки внизу для навигации.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END


async def show_contacts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает контакты магазина"""
    if context.user_data.get('in_conversation', False):
        await update.message.reply_text(
            "⚠️ Сначала закончите заполнение заявки или нажмите /cancel.",
            reply_markup=get_main_keyboard()
        )
        return

    await update.message.reply_text(
        "📞 **Наши контакты**\n\n"
        "📱 **Телефон**\n"
        "+7 (989) 358-55-77\n"
        "Пн–Пт 9:00–18:00, Сб 10:00–15:00\n\n"
        "📧 **Email**\n"
        "info@itcom.ooo\n"
        "Ответим в течение рабочего дня\n\n"
        "👤 **Менеджер в Telegram**\n"
        "@Podushkapro7\n\n"
        "💡 Нажмите **✉️ Написать менеджеру**, чтобы открыть чат!",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )


async def contact_manager(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Связь с менеджером — открывает чат с менеджером в Telegram"""
    if context.user_data.get('in_conversation', False):
        await update.message.reply_text(
            "⚠️ Сначала закончите заполнение заявки или нажмите /cancel.",
            reply_markup=get_main_keyboard()
        )
        return

    keyboard = [
        [InlineKeyboardButton("👤 Написать менеджеру", url="https://t.me/Podushkapro7")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "✉️ **Связь с менеджером**\n\n"
        "Нажмите на кнопку ниже, чтобы открыть чат с менеджером:\n\n"
        "👤 **Менеджер:** @Podushkapro7\n\n"
        "💬 Или просто оставьте заявку через кнопку **🏠 Старт** — мы перезвоним сами!",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена диалога"""
    context.user_data['in_conversation'] = False
    await update.message.reply_text(
        "❌ **Диалог отменён.**\n\n"
        "💡 Используйте кнопки внизу для навигации.\n"
        "🏠 Нажмите **Старт**, чтобы начать заново.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений (для кнопок)"""
    text = update.message.text
    print(f"🔍 handle_text получил: '{text}'")

    if text == "🏠 Главное меню":
        context.user_data['in_conversation'] = False
        await start(update, context)
        return

    if text == "🏠 Старт":
        context.user_data.clear()
        await start_questionnaire(update, context)
        return

    if text == "📞 Контакты":
        await show_contacts(update, context)
        return

    if text == "✉️ Написать менеджеру":
        await contact_manager(update, context)
        return

    if context.user_data.get('in_conversation', False):
        await update.message.reply_text(
            "⚠️ **Сейчас идёт заполнение заявки.**\n\n"
            "Пожалуйста, ответьте на текущий вопрос.\n"
            "Или нажмите /cancel для отмены.",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        return

    await update.message.reply_text(
        "🤔 **Не понял ваш запрос.**\n\n"
        "Пожалуйста, используйте кнопки внизу экрана для навигации:\n"
        "• 🏠 Старт — начать заявку\n"
        "• 📞 Контакты — посмотреть контакты\n"
        "• ✉️ Написать менеджеру — связаться с менеджером",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )