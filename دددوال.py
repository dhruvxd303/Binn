from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import sqlite3

import logging
import sqlite3
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)


# فتح/إنشاء قاعدة البيانات
conn = sqlite3.connect("bot_data.db", check_same_thread=False)  # بدل bot.db
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    message TEXT,
    from_owner INTEGER DEFAULT 0
)
""")


conn.commit()


OWNER_ID = 5135298030  # معرف المالك
CHANNEL_USERNAME = "@m1hoda"  # اسم القناة

# =================== التحقق من الاشتراك ===================
# =================== التحقق من الاشتراك ===================
async def ensure_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id if update.effective_user else None
    if not user_id:
        return False

    # المالك دائمًا مسموح له
    if user_id == OWNER_ID:
        return True

    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        is_member = member.status in ["member", "creator", "administrator"]
    except Exception:
        is_member = False

    if not is_member:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 اشترك الآن", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")],
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")]
        ])
        if update.message:
            await update.message.reply_text(
                "❌ يجب الاشتراك في القناة لاستخدام البوت. اشترك أولاً ثم اضغط تحقق من الاشتراك:",
                reply_markup=keyboard
            )
        elif update.callback_query:
            await update.callback_query.edit_message_text(
                "❌ يجب الاشتراك في القناة لاستخدام البوت. اشترك أولاً ثم اضغط تحقق من الاشتراك:",
                reply_markup=keyboard
            )
        return False

    return True



async def check_subscription(user_id, context):
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "creator", "administrator"]
    except:
        return False

# =================== استقبال الرسائل من المستخدم ===================
async def forward_to_owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # تحقق من الاشتراك أولاً
    if not await ensure_subscription(update, context):
        return  # إذا المستخدم غير مشترك، لا نرسل أي شيء

    user = update.message.from_user

    # ✅ تسجيل المستخدم في قاعدة البيانات
    cur.execute("INSERT OR IGNORE INTO users (user_id, first_name) VALUES (?, ?)", (user.id, user.first_name))
        # ✅ تحديد نوع الرسالة وتخزينها
    msg = update.message
    content_type = "text" if msg.text else "media"
    cur.execute(
    "INSERT INTO messages (user_id, message, from_owner) VALUES (?, ?, 0)",
    (user.id, msg.text or "[نوع رسالة غير نصي]",)
)

    conn.commit()


    # ✅ تحديد نوع الرسالة وتخزينها
    msg = update.message
    content_type = "text" if msg.text else "media"
    cur.execute(
    "INSERT INTO messages (user_id, message, from_owner) VALUES (?, ?, 0)",
    (user.id, msg.text or "[نوع رسالة غير نصي]",)
)


    conn.commit()


    # ===== تحقق الاشتراك =====
    if not await check_subscription(user.id, context):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 اشترك الآن", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")],
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")]
        ])
        await update.message.reply_text(
            "❌ يجب الاشتراك في القناة لاستخدام البوت. اشترك أولاً ثم اضغط تحقق من الاشتراك:",
            reply_markup=keyboard
        )
        return  # لا نرسل الرسالة للمالك إذا المستخدم غير مشترك

    # ===== إرسال الرسالة للمالك =====
    await update.message.reply_text("✅ تم استلام رسالتك وسيتم الرد عليك قريبًا")
    keyboard = [
        [InlineKeyboardButton("💬 رد على الرسالة", callback_data=f"reply_{user.id}")],
        [InlineKeyboardButton("👤 دخول عبر ID", url=f"tg://openmessage?user_id={user.id}")]
    ]
    markup = InlineKeyboardMarkup(keyboard)
    msg = update.message

    try:
        if msg.text:
            await context.bot.send_message(chat_id=OWNER_ID, text=f"📩 رسالة من {user.first_name} (ID:{user.id}):\n\n{msg.text}", reply_markup=markup)
        elif msg.photo:
            await context.bot.send_photo(chat_id=OWNER_ID, photo=msg.photo[-1].file_id, caption=f"📩 رسالة من {user.first_name} (ID:{user.id})\n{msg.caption or ''}", reply_markup=markup)
        elif msg.video:
            await context.bot.send_video(chat_id=OWNER_ID, video=msg.video.file_id, caption=f"📩 رسالة من {user.first_name} (ID:{user.id})\n{msg.caption or ''}", reply_markup=markup)
        elif msg.document:
            await context.bot.send_document(chat_id=OWNER_ID, document=msg.document.file_id, caption=f"📩 رسالة من {user.first_name} (ID:{user.id})\n{msg.caption or ''}", reply_markup=markup)
        elif msg.voice:
            await context.bot.send_voice(chat_id=OWNER_ID, voice=msg.voice.file_id, caption=f"📩 رسالة من {user.first_name} (ID:{user.id})\n{msg.caption or ''}", reply_markup=markup)
        elif msg.animation:
            await context.bot.send_animation(chat_id=OWNER_ID, animation=msg.animation.file_id, caption=f"📩 رسالة من {user.first_name} (ID:{user.id})\n{msg.caption or ''}", reply_markup=markup)
        elif msg.sticker:
            await context.bot.send_sticker(chat_id=OWNER_ID, sticker=msg.sticker.file_id)
        elif msg.audio:
            await context.bot.send_audio(chat_id=OWNER_ID, audio=msg.audio.file_id, caption=msg.caption or "")
        elif msg.video_note:
            await context.bot.send_video_note(chat_id=OWNER_ID, video_note=msg.video_note.file_id)
        else:
            await context.bot.send_message(chat_id=OWNER_ID, text=f"📩 رسالة من {user.first_name} (ID:{user.id}) [نوع رسالة غير مدعوم]", reply_markup=markup)

    except Exception as e:
        await update.message.reply_text(f"❌ فشل إرسال الرسالة للمالك: {e}")

# =================== التعامل مع زر الرد للمالك ===================
async def handle_reply_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    data = query.data

    if user.id != OWNER_ID:
        await query.message.reply_text("❌ لا تملك صلاحية الرد على هذه الرسالة.")
        return

    target_id = int(data.replace("reply_", ""))
    context.user_data["reply_to"] = target_id
    await query.message.reply_text(f"✏️ اكتب الآن رسالتك وسيتم إرسالها للمستخدم ID: {target_id}")

# =================== إرسال الرد من المالك لأي نوع رسالة ===================
async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_to_id = context.user_data.get("reply_to")
    msg = update.message
    prefix = "💬 الرد من المالك:\n"

    if reply_to_id:  # لو المالك يرد
        # ✅ تسجيل رسالة المالك في قاعدة البيانات
        content_type = "text" if msg.text else "media"
        cur.execute(
                 "INSERT INTO messages (user_id, message, from_owner) VALUES (?, ?, 1)",
                  (reply_to_id, msg.text or "[نوع رسالة غير نصي]")
                     )
        conn.commit()

        conn.commit()

        try:
            if msg.text:
                await context.bot.send_message(chat_id=reply_to_id, text=f"{prefix}{msg.text}")
            elif msg.photo:
                await context.bot.send_photo(chat_id=reply_to_id, photo=msg.photo[-1].file_id, caption=f"{prefix}{msg.caption or ''}")
            elif msg.video:
                await context.bot.send_video(chat_id=reply_to_id, video=msg.video.file_id, caption=f"{prefix}{msg.caption or ''}")
            elif msg.document:
                await context.bot.send_document(chat_id=reply_to_id, document=msg.document.file_id, caption=f"{prefix}{msg.caption or ''}")
            elif msg.voice:
                await context.bot.send_voice(chat_id=reply_to_id, voice=msg.voice.file_id, caption=f"{prefix}{msg.caption or ''}")
            elif msg.animation:
                await context.bot.send_animation(chat_id=reply_to_id, animation=msg.animation.file_id, caption=f"{prefix}{msg.caption or ''}")
            elif msg.sticker:
                await context.bot.send_sticker(chat_id=reply_to_id, sticker=msg.sticker.file_id)
            elif msg.audio:
                await context.bot.send_audio(chat_id=reply_to_id, audio=msg.audio.file_id, caption=msg.caption or "")
            elif msg.video_note:
                await context.bot.send_video_note(chat_id=reply_to_id, video_note=msg.video_note.file_id)
            else:
                await context.bot.send_message(chat_id=reply_to_id, text=f"{prefix}[نوع رسالة غير مدعوم]")

            context.user_data.pop("reply_to", None)
            await msg.reply_text("✅ تم إرسال الرسالة للمستخدم.")
        except Exception as e:
            await msg.reply_text(f"❌ فشل إرسال الرد: {e}")
    else:  # لو المستخدم يرسل أي رسالة
        await forward_to_owner(update, context)
