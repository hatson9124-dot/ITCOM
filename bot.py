from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler
import config
import handlers
import db


def main():
    print("🚀 Запуск бота...")
    db.init_db()

    application = Application.builder().token(config.BOT_TOKEN).build()

    # ====================================================
    # 1. НАСТРАИВАЕМ ДИАЛОГ (ОПРОСНИК)
    # ====================================================
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler('start', handlers.start_questionnaire),
            MessageHandler(filters.Regex('^🏠 Старт$'), handlers.start_questionnaire)
        ],
        states={
            handlers.CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.city_received)],
            handlers.CONTACT: [MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.contact_received)],
            handlers.PRODUCT: [MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.product_received)],
        },
        fallbacks=[CommandHandler('cancel', handlers.cancel)],
        allow_reentry=True,
    )

    application.add_handler(conv_handler)

    # ====================================================
    # 2. КОМАНДЫ АДМИНИСТРАТОРОВ
    # ====================================================
    async def show_leads(update, context):
        user_id = str(update.effective_user.id)
        if user_id not in config.ADMIN_IDS:
            await update.message.reply_text("⛔ У вас нет прав для этой команды.")
            return

        leads = db.get_all_leads()
        if not leads:
            await update.message.reply_text("📭 Заявок пока нет.")
            return

        text = "📋 **Список заявок:**\n\n"
        for lead in leads:
            # lead[0]=id, lead[1]=user_id, lead[2]=username, lead[3]=city, lead[4]=contact, lead[5]=product, lead[6]=created_at
            text += f"№{lead[0]} | {lead[3]} | {lead[4]} | {lead[5]} | @{lead[2]}\n"

        text += "\n\n🗑️ Для удаления заявки:\n/delete_lead НОМЕР"
        text += "\n🧹 Для очистки всех:\n/clear_leads"

        await update.message.reply_text(text, parse_mode=None)

    async def delete_lead(update, context):
        user_id = str(update.effective_user.id)
        if user_id not in config.ADMIN_IDS:
            await update.message.reply_text("⛔ У вас нет прав для этой команды.")
            return

        try:
            lead_id = int(context.args[0])
        except (IndexError, ValueError):
            await update.message.reply_text("❌ Используйте: /delete_lead НОМЕР\nНапример: /delete_lead 3")
            return

        all_leads = db.get_all_leads()
        lead_exists = any(lead[0] == lead_id for lead in all_leads)

        if not lead_exists:
            await update.message.reply_text(f"❌ Заявка с номером {lead_id} не найдена.")
            return

        db.delete_lead(lead_id)
        await update.message.reply_text(f"✅ Заявка №{lead_id} удалена.")

    async def clear_leads(update, context):
        user_id = str(update.effective_user.id)
        if user_id not in config.ADMIN_IDS:
            await update.message.reply_text("⛔ У вас нет прав для этой команды.")
            return

        all_leads = db.get_all_leads()
        if not all_leads:
            await update.message.reply_text("📭 Заявок и так нет.")
            return

        count = len(all_leads)
        await update.message.reply_text(
            f"⚠️ Вы уверены, что хотите удалить ВСЕ {count} заявок?\n"
            f"Напишите **ДА** или **DA** для подтверждения, или **НЕТ** для отмены.",
            parse_mode="Markdown"
        )
        context.user_data['waiting_clear_confirm'] = True

    async def handle_clear_confirm(update, context):
        if context.user_data.get('waiting_clear_confirm'):
            user_input = update.message.text.strip().upper()
            print(f"🔍 Получен ответ на очистку: '{user_input}'")

            if user_input in ["ДА", "DA"]:
                count = db.clear_all_leads()
                await update.message.reply_text(f"🧹 Все {count} заявок удалены.")
            elif user_input in ["НЕТ", "НЕ", "Н", "NET", "NO"]:
                await update.message.reply_text("❌ Очистка отменена.")
            else:
                await update.message.reply_text(
                    "❌ Пожалуйста, напишите **ДА** или **DA** для подтверждения,\n"
                    "или **НЕТ** для отмены.",
                    parse_mode="Markdown"
                )
                return

            context.user_data['waiting_clear_confirm'] = False

    # Регистрируем команды админов
    application.add_handler(CommandHandler("leads", show_leads))
    application.add_handler(CommandHandler("delete_lead", delete_lead))
    application.add_handler(CommandHandler("clear_leads", clear_leads))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_clear_confirm))

    # ====================================================
    # 3. ОБРАБОТЧИК КНОПОК (handle_text)
    # ====================================================
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handlers.handle_text
    ), group=999)

    print("🤖 Бот запущен... Ожидаю сообщения...")
    application.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()