from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def dashboard_keyboard():

    keyboard = [
        [
            InlineKeyboardButton(
                "🔗 لینک اختصاصی من",
                callback_data="my_link"
            )
        ],
        [
            InlineKeyboardButton(
                "📩 پیام‌های دریافتی",
                callback_data="messages"
            )
        ],
        [
            InlineKeyboardButton(
                "🚫 بلاک شده‌ها",
                callback_data="blocked"
            )
        ],
        [
            InlineKeyboardButton(
                "🟢 روشن / 🔴 خاموش",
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



def after_message_keyboard():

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
        ]
    ]

    return InlineKeyboardMarkup(keyboard)
