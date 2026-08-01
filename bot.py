import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from config import TOKEN, ADMIN_ID

from database import (
    create_tables,
    add_user,
    get_user,
    get_link,
    save_link,
    save_message,
    get_message,
    get_message_by_id,
    mark_seen,
    block_user,
    is_blocked,
    get_blocked_users,
    unblock_user,
    ban_user,
    is_banned,
    unban_user,
    get_banned_users,
    add_warning,
    clear_warnings,
    toggle_status,
    get_status,
)

from keyboards import (
    dashboard_keyboard,
    message_keyboard,
    after_message_keyboard,
    admin_report_keyboard,
    unban_keyboard,
    random_chat_keyboard,
)


BOT_USERNAME = "SLR_ChatBot"

reply_users = {}
waiting_users = {}
last_senders = {}
random_waiting = []
random_chats = {}
random_reports = {}

async def unban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return

    users = get_banned_users()

    if not users:
        await update.message.reply_text(
            "✅ هیچ کاربری بن نیست."
        )
        return

    keyboard = []

    for user in users:

        keyboard.append(
            [
                InlineKeyboardButton(
                    f"🔓 {user[0]}",
                    callback_data=f"unban_{user[0]}"
                )
            ]
        )

    await update.message.reply_text(
        "🚫 لیست کاربران بن شده:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def remove_from_waiting(user_id, context):

    await asyncio.sleep(60)

    if user_id in random_waiting:

        random_waiting.remove(user_id)

        await context.bot.send_message(
            chat_id=user_id,
            text=
            "😔 کسی برای ارتباط با شما پیدا نشد.\n\n"
            "لطفاً بعداً دوباره تلاش کنید. 🙏\n\n"
            "🔎 امیدواریم دفعه بعد یک نفر پیدا شود!"
        )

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
                    f"👤 در حال شروع چت با:\n"
                    f"{target[1]}\n\n"
                    "پیامت را بنویس 👇"
                )

                return


    await update.message.reply_text(
        f"سلام {user.first_name} 👋\n\n"
        "به ربات چت ناشناس خوش آمدی ❤️\n\n"
        "از منوی زیر استفاده کن:",
        reply_markup=dashboard_keyboard()
    )

async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id in random_chats:

        other_user = random_chats[user_id]

        sent = await context.bot.send_message(
            chat_id=other_user,
            text=update.message.text,
        )
        random_reports[sent.message_id] = {
            "user_id": user_id,
            "message_id": sent.message_id,
            "chat_id": other_user
        }

        await context.bot.edit_message_reply_markup(
            chat_id=other_user,
            message_id=sent.message_id,
            reply_markup=random_chat_keyboard(sent.message_id)
        )

        return

    ban_days = is_banned(user_id)

    if ban_days:

        await update.message.reply_text(
            f"🚫 شما به مدت {ban_days} روز دیگر از ارسال پیام محروم هستید."
        )

        return


    if user_id in reply_users:

        receiver = reply_users[user_id]

        await context.bot.send_message(
            chat_id=receiver,
            text="💬 پاسخ جدید:\n\n" + update.message.text
        )

        del reply_users[user_id]

        return


    if user_id in waiting_users:

        receiver_id = waiting_users[user_id]


        if get_status(receiver_id) == 0:

            await update.message.reply_text(
                "❌ این کاربر فعلاً دریافت پیام را خاموش کرده است."
            )

            del waiting_users[user_id]

            return


        if is_blocked(receiver_id, user_id):

            await update.message.reply_text(
                "❌ شما توسط این کاربر بلاک شده‌اید."
            )

            return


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

        return

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    print("BUTTON:", query.data)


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


    elif query.data == "connect":

        if user_id in random_waiting:
            await query.message.reply_text(
                "⏳ شما در صف انتظار هستید."
            )
            return

        if random_waiting:

            other_user = random_waiting.pop(0)

            random_chats[user_id] = other_user
            random_chats[other_user] = user_id

            await context.bot.send_message(
                chat_id=user_id,
                text="✅ یک کاربر ناشناس پیدا شد!\n\n💬 گفتگو شروع شد."
            )

            await context.bot.send_message(
                chat_id=other_user,
                text="✅ یک کاربر ناشناس پیدا شد!\n\n💬 گفتگو شروع شد."
            )

        else:

            random_waiting.append(user_id)

            await query.message.reply_text(
                "🔎 در حال پیدا کردن یک کاربر ناشناس برای شما...\n\n"
                "لطفاً صبر کنید."
            )

            asyncio.create_task(remove_from_waiting(user_id, context))

    elif query.data == "view_message":

        msg = get_message(user_id)

        if msg:

            message_id = msg[0]

            sender_id = msg[1]

            last_senders[user_id] = sender_id

            await context.bot.copy_message(
                chat_id=user_id,
                from_chat_id=sender_id,
                message_id=msg[2],
                reply_markup=after_message_keyboard(msg[2])
            )

            mark_seen(message_id)

        else:

            await query.message.reply_text(
                "📭 پیامی وجود ندارد."
            )


    elif query.data == "block":

        if user_id in last_senders:

            block_user(
                user_id,
                last_senders[user_id]
            )

            await query.message.reply_text(
                "🚫 کاربر بلاک شد."
            )

        else:

            await query.message.reply_text(
                "❌ کاربری برای بلاک کردن پیدا نشد."
            )


    elif query.data.startswith("unblock_"):

        blocked_id = int(query.data.split("_")[1])

        unblock_user(
            user_id,
            blocked_id
        )

        await query.message.reply_text(
            "✅ کاربر از بلاک خارج شد."
        )


    elif query.data == "blocked":

        blocked = get_blocked_users(user_id)

        if blocked:

            keyboard = []

            for item in blocked:

                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"🔓 {item[0]}",
                            callback_data=f"unblock_{item[0]}"
                        )
                    ]
                )


            await query.message.reply_text(
                "🚫 کاربران بلاک شده:",

                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        else:

            await query.message.reply_text(
                "🚫 لیست بلاک شده‌ها خالی است."
            )


    elif query.data == "reply":

        if user_id in last_senders:

            reply_users[user_id] = last_senders[user_id]

            await query.message.reply_text(
                "💬 پاسخ خود را بنویسید."
            )

        else:

            await query.message.reply_text(
                "❌ گیرنده‌ای برای پاسخ پیدا نشد."
            )

    elif query.data.startswith("report_random_chat_"):

        message_id = int(query.data.split("_")[3])

        report_data = random_reports.get(message_id)

        if report_data:

            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"⚠️ گزارش چت ناشناس\n\nکاربر: {report_data['user_id']}\nآیدی پیام: {message_id}",
                reply_markup=admin_report_keyboard(report_data["user_id"])
            )

            await context.bot.copy_message(
                chat_id=ADMIN_ID,
                from_chat_id=report_data["chat_id"],
                message_id=report_data["message_id"]
            )

            await query.message.reply_text(
                "✅ گزارش برای مدیریت ارسال شد."
            )
            random_reports.pop(message_id, None)

        else:

            await query.message.reply_text(
                "❌ اطلاعات این گزارش پیدا نشد."
            )


    elif query.data.startswith("report_"):

        reported_message_id = int(query.data.split("_")[1])

        report = get_message_by_id(reported_message_id)

        if report:

            sender_id = report[0]

            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"⚠️ گزارش جدید\n\nشناسه پیام: {reported_message_id}",
                reply_markup=admin_report_keyboard(sender_id)
            )

            await context.bot.copy_message(
                chat_id=ADMIN_ID,
                from_chat_id=sender_id,
                message_id=report[2]
            )

            await query.message.reply_text(
                "✅ گزارش ارسال شد."
            )


    elif query.data == "status":

        new_status = toggle_status(user_id)

        if new_status == 1:
            await query.message.reply_text(
                "🟢 دریافت پیام روشن شد."
            )
        else:
            await query.message.reply_text(
                "🔴 دریافت پیام خاموش شد."
            )

    elif query.data.startswith("warn_"):

        warned_user = int(query.data.split("_")[1])

        warning_count = add_warning(warned_user)

        if warning_count == 1:

            await context.bot.send_message(
                chat_id=warned_user,
                text=
                "⚠️ هشدار اول\n\n"
                "یک گزارش درباره فعالیت شما در ربات ثبت شده است.\n\n"
                "لطفاً هنگام استفاده از ربات، قوانین و احترام به دیگر کاربران را رعایت کنید.\n\n"
                "این پیام به عنوان یادآوری و فرصت اصلاح رفتار شما ارسال شده است.\n"
                "در صورت تکرار موارد مشابه، ممکن است محدودیت‌هایی برای حساب شما اعمال شود.\n\n"
                "از همکاری شما ممنونیم 🙏"
            )

            await query.message.reply_text(
                "✅ هشدار اول صادر شد."
            )


        elif warning_count == 2:

            await context.bot.send_message(
                chat_id=warned_user,
                text=
                "⚠️ هشدار دوم\n\n"
                "دومین گزارش درباره فعالیت شما در ربات ثبت شده است.\n\n"
                "با وجود هشدار قبلی، یک مورد مشابه دوباره گزارش شده است.\n\n"
                "ما به کاربران فرصت اصلاح می‌دهیم، اما حفظ امنیت و آرامش محیط ربات برای همه اهمیت دارد.\n\n"
                "در صورت تکرار دوباره، حساب شما به مدت ۷ روز از ارسال پیام محدود خواهد شد.\n\n"
                "لطفاً قوانین ربات را رعایت کنید.\n\n"
                "از همکاری شما سپاسگزاریم 🙏"
            )

            await query.message.reply_text(
                "⚠️ هشدار دوم صادر شد."
            )


        else:

            await query.message.reply_text(
                "⚠️ این کاربر قبلاً دو هشدار دریافت کرده است.\n"
                "در صورت نیاز از گزینه بن ۷ روزه استفاده کنید."
            )


    elif query.data.startswith("ban_"):

        banned_user = int(query.data.split("_")[1])

        ban_user(
            banned_user,
            7
        )

        clear_warnings(banned_user)

        await query.message.reply_text(
            "✅ کاربر به مدت ۷ روز محدود شد."
        )


    elif query.data == "ignore_report":

        await query.message.reply_text(
            "✅ گزارش رد شد."
        )

    elif query.data == "end_random_chat":

        if user_id in random_chats:

            other_user = random_chats[user_id]

            del random_chats[user_id]

            if other_user in random_chats:
                del random_chats[other_user]

            await query.message.reply_text(
                "🚪 گفتگو پایان یافت."
            )

            await context.bot.send_message(
                chat_id=other_user,
                text="🚪 طرف مقابل گفتگو را پایان داد."
            )

        else:

            await query.message.reply_text(
                "❌ شما در مکالمه‌ای نیستید."
            )


    elif query.data == "block_random_chat":

        if user_id in random_chats:

            other_user = random_chats[user_id]

            block_user(
                user_id,
                other_user
            )

            await query.message.reply_text(
                "🚫 کاربر بلاک شد."
            )


    elif query.data.startswith("unban_"):

        user = int(query.data.split("_")[1])

        unban_user(user)

        clear_warnings(user)

        await query.message.reply_text(
            "✅ کاربر از بن خارج شد."
        )


    else:

       await query.message.reply_text(
           "🚧 این بخش هنوز در حال ساخته شدن است."
        )

def main():

    create_tables()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(CommandHandler("unban", unban_command))

    app.add_handler(
        CallbackQueryHandler(buttons)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            receive_message
        )
    )

    print("BOT STARTED")

    app.run_polling()


if __name__ == "__main__":
    main()
