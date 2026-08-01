from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def dashboard_keyboard():

    keyboard = [
        [
            InlineKeyboardButton(
                "لینک اختصاصی من🔗",
                callback_data="my_link"
            )
        ],
        [

            InlineKeyboardButton(
                "به یه ناشناس وصلم کن🕵️",
                callback_data="connect"
            )
        ],
        [
            InlineKeyboardButton(
                "پیام‌های دریافتی📩",
                callback_data="messages"
            )
        ],
        [
            InlineKeyboardButton(
                "بلاک شده‌ها🚫",
                callback_data="blocked"
            )
        ],
        [
            InlineKeyboardButton(
                "روشن🟢 / خاموش🔴",
                callback_data="status"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)



def message_keyboard():

    keyboard = [
        [
            InlineKeyboardButton(
                "👀 دیدن پیام",
                callback_data="view_message"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)



def after_message_keyboard(message_id):

    keyboard = [
        [
            InlineKeyboardButton(
                "💬 پاسخ دادن",
                callback_data="reply"
            ),
            InlineKeyboardButton(
                "🚫 بلاک کردن",
                callback_data="block"
            )
        ],
        [
            InlineKeyboardButton(
                "⚠️ گزارش",
                callback_data=f"report_{message_id}"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)

def admin_report_keyboard(user_id):

    keyboard = [
        [
            InlineKeyboardButton(
                "⚠️ اخطار",
                callback_data=f"warn_{user_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🚫 بن ۷ روزه",
                callback_data=f"ban_{user_id}"
            ),
            InlineKeyboardButton(
                "✅ رد گزارش",
                callback_data="ignore_report"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)

def unban_keyboard(user_id):

    keyboard = [
        [
            InlineKeyboardButton(
                "🔓 رفع بن",
                callback_data=f"unban_{user_id}"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)

def random_chat_keyboard(message_id):

    keyboard = [
        [
            InlineKeyboardButton(
                "🚪 پایان گفتگو",
                callback_data="end_random_chat"
            )
        ],
        [
            InlineKeyboardButton(
                "🚫 بلاک",
                callback_data="block_random_chat"
            ),
            InlineKeyboardButton(
                "⚠️ گزارش",
                callback_data=f"report_random_chat_{message_id}"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)
