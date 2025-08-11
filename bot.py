from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ======= CONFIGURACIÓN =======
TOKEN = "PON_AQUI_TU_TOKEN"
ADMIN_ID = 123456789  # Tu ID de Telegram (lo explico abajo cómo sacarlo)
# ==============================

user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("¡Hola! Escribe /reseña para comenzar.")

async def reseña(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data[update.effective_user.id] = {"step": 1}
    await update.message.reply_text("Por favor, envíame tu número de pedido.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid not in user_data:
        return

    step = user_data[uid]["step"]

    if step == 1:
        user_data[uid]["pedido"] = update.message.text
        user_data[uid]["step"] = 2
        await update.message.reply_text("Ahora envíame tu email de PayPal.")
    elif step == 2:
        user_data[uid]["paypal"] = update.message.text
        user_data[uid]["step"] = 3
        await update.message.reply_text("Por último, envíame el link de tu reseña.")
    elif step == 3:
        user_data[uid]["link"] = update.message.text
        await update.message.reply_text("✅ ¡Gracias! He enviado la información al administrador.")

        mensaje = (
            f"📦 Pedido: {user_data[uid]['pedido']}\n"
            f"📧 PayPal: {user_data[uid]['paypal']}\n"
            f"🔗 Reseña: {user_data[uid]['link']}"
        )
        await context.bot.send_message(chat_id=ADMIN_ID, text=mensaje)
        del user_data[uid]

async def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reseña", reseña))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
