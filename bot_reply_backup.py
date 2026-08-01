from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from config import TOKEN
from database import (
    create_tables,
    add_user,
    get_user,
    get_link,
    save_link,
    save_message,
    get_message,
    mark_seen
)

from keyboards import (
    dashboard_keyboard,
    message_keyboard,
    after_message_keyboard
)


BOT_USERNAME = "SLR_ChatBot"

waiting_users = {}
reply_users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    add_user(
        user.id,
        user.first_name
    )

    if context.args:

        target_id = context.args[0]

        if target_id.isdigit():

            target_id = int(target_id)

            target = get_user(target_id)

            if target:

                waiting_users[user.id] = target_id

                await update.message.reply_text(
                    f"👤 در حال ارسال پیام به:\n"
                    f"{target[1]}\n\n"
                    "پیامت را بنویس 👇"
                )

                return


    await update.message.reply_text(
        f"سلام {user.first_name} 👋\n\n"
        "به ربات پیام ناشناس خوش آمدی 🤖\n\n"
        "داشبورد:",
        reply_markup=dashboard_keyboard()
    )


async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id in waiting_users:

        receiver_id = waiting_users[user_id]

        save_message(
            user_id,
            receiver_id,
            update.message.message_id
        )

        await context.bot.send_message(
            chat_id=receiver_id,
            text="📩 شما یک پیام جدید دریافت کردید",
            reply_markup=message_keyboard()
        )

        await update.message.reply_text(
            "✅ پیام شما ارسال شد."
        )

        del waiting_users[user_id]


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id


    if query.data == "my_link":

        link = get_link(user_id)

        if not link:

            link = f"https://t.me/{BOT_USERNAME}?start={user_id}"

            save_link(
                user_id,
                link
            )

        await query.message.reply_text(
            f"🔗 لینک اختصاصی شما:\n\n{link}"
        )


    elif query.data == "view_message":

        msg = get_message(user_id)

        if msg:

            message_id = msg[0]

            sender_id = msg[1]

            await context.bot.copy_message(
                chat_id=user_id,
                from_chat_id=sender_id,
                message_id=msg[2]
            )

            mark_seen(message_id)

            await query.message.reply_text(
                "انتخاب کن:",
                reply_markup=after_message_keyboard()
            )

        else:

            await query.message.reply_text(
                "پیامی وجود ندارد."
            )


    elif query.data == "block":

        await query.message.reply_text(
            "🚫 کاربر بلاک شد."
        )


    elif query.data == "reply":

        msg = get_message(user_id)

        if msg:
            reply_users[user_id] = msg[1]

        await query.message.reply_text(
            "💬 پاسخ خود را بنویسید."
        )

    else:

        await query.message.reply_text(
            "این بخش هنوز در حال ساخت است 🚧"
        )

def main():

    create_tables()

    app = Application.builder().token(TOKEN).build()


    app.add_handler(
        CommandHandler("start", start)
    )


    app.add_handler(
        CallbackQueryHandler(buttons)
    )


    app.add_handler(
        MessageHandler(
            filters.ALL,
            receive_message
        )
    )


    print("Bot Started ✅")

    app.run_polling()


if __name__ == "__main__":
    main()
