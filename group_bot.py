# -*- coding: utf-8 -*-
"""
بات مدیریت گروه تلگرام
امکانات:
- خوشامدگویی به اعضای جدید
- حذف خودکار پیام‌های حاوی لینک (ضد اسپم)
- حذف خودکار فحش/کلمات ممنوعه
- دستور سکوت (mute) و اخراج (kick) برای ادمین‌ها
"""

from telegram import Update, ChatPermissions
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ChatMemberHandler,
    filters,
    ContextTypes,
)

# ============================================
# تنظیمات - این قسمت رو خودت پر کن
# ============================================
BOT_TOKEN = "8737869768:AAHXbya7-IgGe4g9mUl5dxz49EkAgmNgVho"  # توکن از BotFather

# لیست کلمات ممنوعه (خودت می‌تونی اضافه/کم کنی)
BANNED_WORDS = ["فحش1", "فحش2", "توهین1"]

# ============================================
# تابع خوشامدگویی به عضو جدید
# ============================================
async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        await update.message.reply_text(
            f"سلام {member.first_name} عزیز، به گروه خوش اومدی! 🎉\n"
            f"لطفاً قوانین گروه رو رعایت کن."
        )

# ============================================
# تابع چک کردن پیام‌ها (ضد اسپم + ضد فحش)
# ============================================
async def check_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    text = message.text.lower()

    # چک کردن لینک
    contains_link = "http://" in text or "https://" in text or "t.me/" in text

    # چک کردن کلمات ممنوعه
    contains_banned_word = any(word in text for word in BANNED_WORDS)

    if contains_link or contains_banned_word:
        try:
            await message.delete()
            warning = await context.bot.send_message(
                chat_id=message.chat_id,
                text=f"⚠️ پیام {message.from_user.first_name} به دلیل نقض قوانین گروه حذف شد.",
            )
        except Exception as e:
            print(f"خطا در حذف پیام: {e}")

# ============================================
# دستور سکوت کردن یک کاربر (فقط ادمین)
# استفاده: روی پیام فرد ریپلای کن و بنویس /mute
# ============================================
async def mute_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user

    # چک کردن ادمین بودن فرستنده دستور
    member = await chat.get_member(user.id)
    if member.status not in ["administrator", "creator"]:
        await update.message.reply_text("فقط ادمین‌ها می‌تونن این دستور رو بزنن.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("باید روی پیام فرد مورد نظر ریپلای کنی.")
        return

    target_user = update.message.reply_to_message.from_user

    await context.bot.restrict_chat_member(
        chat_id=chat.id,
        user_id=target_user.id,
        permissions=ChatPermissions(can_send_messages=False),
    )
    await update.message.reply_text(f"{target_user.first_name} ساکت شد.")

# ============================================
# دستور اخراج یک کاربر (فقط ادمین)
# استفاده: روی پیام فرد ریپلای کن و بنویس /kick
# ============================================
async def kick_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user

    member = await chat.get_member(user.id)
    if member.status not in ["administrator", "creator"]:
        await update.message.reply_text("فقط ادمین‌ها می‌تونن این دستور رو بزنن.")
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("باید روی پیام فرد مورد نظر ریپلای کنی.")
        return

    target_user = update.message.reply_to_message.from_user

    await context.bot.ban_chat_member(chat_id=chat.id, user_id=target_user.id)
    await context.bot.unban_chat_member(chat_id=chat.id, user_id=target_user.id)  # اجازه ورود دوباره
    await update.message.reply_text(f"{target_user.first_name} از گروه اخراج شد.")

# ============================================
# دستور راهنما
# ============================================
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "دستورات ادمین:\n"
        "/mute - ساکت کردن فرد (باید ریپلای کنی)\n"
        "/kick - اخراج فرد (باید ریپلای کنی)\n"
    )

# ============================================
# اجرای اصلی بات
# ============================================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # هندلر خوشامدگویی
    app.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member)
    )

    # هندلر چک کردن پیام‌ها (ضد اسپم و فحش)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_message))

    # دستورات ادمین
    app.add_handler(CommandHandler("mute", mute_user))
    app.add_handler(CommandHandler("kick", kick_user))
    app.add_handler(CommandHandler("help", help_command))

    print("بات روشن شد...")
    app.run_polling()

if __name__ == "__main__":
    main()
