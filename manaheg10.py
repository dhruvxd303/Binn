import telegram
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton, BotCommand
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)
import sqlite3
import datetime
import pytz

# استيراد المواد من الملف الخارجي
from materials import first_semester_materials, second_semester_materials, useful_books 
from دددوال import forward_to_owner, handle_text_message, handle_reply_button


# بيانات البوت
BOT_TOKEN = "7257484938:AAE6md8Nq3APx5couzCEeh_L3g_hTfG5LmE"
CHANNEL_USERNAME = "@m1hoda"
OWNER_ID = 5135298030
DEVELOPER_LINK = "https://t.me/ho3za"
# قاعدة البيانات
# ----------------------------
conn = sqlite3.connect("bot_data.db", check_same_thread=False)
cur = conn.cursor()
# ✅ إنشاء الجداول لو مش موجودة
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    first_name TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    message TEXT,
    from_owner INTEGER DEFAULT 0
)
""")
conn.commit()


# =================== الكيبورد المثبت ===================
# def main_keyboard():
#     keyboard = [
#         [KeyboardButton("🏠 القائمة الرئيسية"), KeyboardButton("👨‍💻 تواصل مع المطور")]
#     ]
#     return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

# =================== دالة لإضافة أزرار التنقل الثابتة ===================
def add_nav_buttons(keyboard, back_callback):
    keyboard.append([
        InlineKeyboardButton("🔙 رجوع", callback_data=back_callback),
        InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")
    ])
    return InlineKeyboardMarkup(keyboard)

# =================== القوائم ===================
def main_menu():
    keyboard = [
        [InlineKeyboardButton("📚 المناهج الدراسية", callback_data="curriculum"),
         InlineKeyboardButton("📝 مذكرات مفيدة", callback_data="useful_books")],
        [InlineKeyboardButton("👨‍💻  مطور البوت", url=DEVELOPER_LINK),
         InlineKeyboardButton("📢 قنوات أخرى", callback_data="other_channels")],
        [InlineKeyboardButton("✉️ تواصل مع المشرفين", callback_data="contact_admins")],
        [InlineKeyboardButton("👨‍💻  قناة مطور البوت", url="https://t.me/m1hoda")]

    ]
    return InlineKeyboardMarkup(keyboard)

def curriculum_menu():
    keyboard = [
        [InlineKeyboardButton("📖 الفصل الدراسي الأول", callback_data="first_semester")],
        [InlineKeyboardButton("📖 الفصل الدراسي الثاني", callback_data="second_semester")]
    ]
    return add_nav_buttons(keyboard, back_callback="main_menu")


def semester_menu(semester):
    keyboard = [
        [InlineKeyboardButton("🕌المعهد الديني", callback_data=f"{semester}|religious")],
        [InlineKeyboardButton("🏫 التعليم العام", callback_data=f"{semester}|general")],
        [InlineKeyboardButton("♿ التربية الخاصة", callback_data=f"{semester}|private")]
    ]
    return add_nav_buttons(keyboard, back_callback="curriculum")
# المعهد الديني
def religious_institute_menu(semester):
    keyboard = [
        [InlineKeyboardButton("🔰 الصف السادس", callback_data=f"{semester}|grade6_rel")],
        [InlineKeyboardButton("🔰 الصف السابع", callback_data=f"{semester}|grade7_rel")],
        [InlineKeyboardButton("🔰 الصف الثامن", callback_data=f"{semester}|grade8_rel")],
        [InlineKeyboardButton("🔰 الصف التاسع", callback_data=f"{semester}|grade9_rel")],
        [InlineKeyboardButton("🔰 الصف العاشر", callback_data=f"{semester}|grade10_rel")],
        [InlineKeyboardButton("🔰 الصف الحادي عشر", callback_data=f"{semester}|grade11_rel")],
        [InlineKeyboardButton("🔰 الصف الثاني عشر", callback_data=f"{semester}|grade12_rel")]
    ]
    return add_nav_buttons(keyboard, back_callback=semester)

def private_school_grades_menu(school_key, semester):
    if school_key in ["private_school1", "private_school2", "private_school3"]:
        grades = ["grade6", "grade7", "grade8", "grade9"]
        grade_names = ["🔰 الصف السادس", "🔰 الصف السابع", "🔰 الصف الثامن", "🔰 الصف التاسع"]
    elif school_key == "private_school4":
        grades = ["grade10", "grade11", "grade12"]
        grade_names = ["🔰 الصف العاشر", "🔰 الصف الحادي عشر", "🔰 الصف الثاني عشر"]
    else:
        grades = []
        grade_names = []

    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"{semester}|{school_key}|{grade}")]
        for name, grade in zip(grade_names, grades)
    ]
    return add_nav_buttons(keyboard, back_callback=f"{semester}|private")




def general_education_menu(semester):
    keyboard = [
        [InlineKeyboardButton("رياض الأطفال", callback_data=f"{semester}|reyad")],
        [InlineKeyboardButton("1️⃣ الصف الأول", callback_data=f"{semester}|grade1"),
         InlineKeyboardButton("2️⃣ الصف الثاني", callback_data=f"{semester}|grade2")],
        [InlineKeyboardButton("3️⃣ الصف الثالث", callback_data=f"{semester}|grade3"),
         InlineKeyboardButton("4️⃣ الصف الرابع", callback_data=f"{semester}|grade4")],
        [InlineKeyboardButton("5️⃣ الصف الخامس", callback_data=f"{semester}|grade5"),
         InlineKeyboardButton("6️⃣ الصف السادس", callback_data=f"{semester}|grade6")],
        [InlineKeyboardButton("7️⃣ الصف السابع", callback_data=f"{semester}|grade7"),
         InlineKeyboardButton("8️⃣ الصف الثامن", callback_data=f"{semester}|grade8")],
        [InlineKeyboardButton("9️⃣ الصف التاسع", callback_data=f"{semester}|grade9"),
         InlineKeyboardButton("🔟 الصف العاشر", callback_data=f"{semester}|grade10")],
        [InlineKeyboardButton("1️⃣1️⃣ الصف الحادي عشر أدبي", callback_data=f"{semester}|grade11_lit"),
         InlineKeyboardButton("1️⃣1️⃣ الصف الحادي عشر علمي", callback_data=f"{semester}|grade11_sci")],
        [InlineKeyboardButton("1️⃣2️⃣ الصف الثاني عشر أدبي", callback_data=f"{semester}|grade12_lit"),
         InlineKeyboardButton("1️⃣2️⃣ الصف الثاني عشر علمي", callback_data=f"{semester}|grade12_sci")]
    ]
    return add_nav_buttons(keyboard, back_callback=semester)

# التعليم الخاص
def private_education_menu(semester):
    keyboard = [
        [InlineKeyboardButton("🧠المتوسطة الشلل الدماغي وزراعة قوقعة", callback_data=f"{semester}|private_school1")],
        [InlineKeyboardButton("🐢المتوسط بطئ التعلم", callback_data=f"{semester}|private_school2")],
        [InlineKeyboardButton("♿المتوسط تربية خاصة", callback_data=f"{semester}|private_school3")],
        [InlineKeyboardButton("🎓الثانوية شلل دماغي وزراعة قوقع", callback_data=f"{semester}|private_school4")]
    ]
    return add_nav_buttons(keyboard, back_callback=semester)


def build_useful_books_keyboard():
    keyboard = []
    buttons = []

    for i, name in enumerate(useful_books.keys()):
        callback = f"useful|{i}"
        buttons.append(InlineKeyboardButton(f"📖 {name}", callback_data=callback))

    # ترتيب كل صف فيه زرين
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]

    return add_nav_buttons(keyboard, back_callback="main_menu")



def other_channels_menu():
    keyboard = [
        [InlineKeyboardButton("📚 قناة ا.عهود فايز التعليمية", url="https://t.me/Ohuod_supplies")],
        [InlineKeyboardButton("🎨✨🖌️🖍️🖼️ التقارير والتصميم", url="https://t.me/m1hoda")],
        [InlineKeyboardButton("📚 Eyad Al Yaqub ( English )", url="https://t.me/eyadalyaqub1979")],
    ]
    return add_nav_buttons(keyboard, back_callback="main_menu")

# =================== التحقق من الاشتراك ===================
async def check_subscription(user_id, context):
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "creator", "administrator"]
    except:
        return False
    

# /panel (للمالك فقط)
async def send_remaining_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    cur.execute("SELECT user_id, first_name FROM users")
    users = cur.fetchall()

    MAX_DISPLAY = 99
    remaining_users = users[MAX_DISPLAY:]

    if remaining_users:
        text = "📋 بقية المستخدمين:\n\n"
        text += "\n".join([f"{name} ({user_id})" for user_id, name in remaining_users])
        await query.message.reply_text(text)
    else:
        await query.message.reply_text("لا يوجد مستخدمين إضافيين.")

# ----------------------------
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        if update.message:
            return await update.message.reply_text("❌ هذا الأمر مخصص للمالك فقط.")
        elif update.callback_query:
            return await update.callback_query.answer("❌ هذا الأمر مخصص للمالك فقط.", show_alert=True)

    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM messages WHERE from_owner=0")
    total_messages = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM messages WHERE from_owner=1")
    owner_replies = cur.fetchone()[0]

    egypt_tz = pytz.timezone('Africa/Cairo')
    now = datetime.datetime.now(egypt_tz)  

    text = (
        "📊 لوحة التحكم\n\n"
        f"👥 عدد المستخدمين: {total_users}\n"
        f"💌 عدد الرسائل المستلمة: {total_messages}\n"
        f"✏️ عدد ردود المالك: {owner_replies}\n\n"
        f"🕒 آخر تحديث: {now.strftime('%H:%M:%S')}"
    )

    # تجهيز لوحة الأزرار
    keyboard = []
    cur.execute("SELECT user_id, first_name FROM users")
    users = cur.fetchall()

    MAX_DISPLAY = 99  # أقصى عدد مستخدمين يظهر في اللوحة

    if users:
        # نعرض أول 99 مستخدم فقط
        for user_id, name in users[:MAX_DISPLAY]:
            keyboard.append([InlineKeyboardButton(f"{name} ({user_id})", url=f"tg://openmessage?user_id={user_id}")])
        
        # زر تحديث
        keyboard.append([InlineKeyboardButton("🔄 تحديث", callback_data="refresh_panel")])

        # إذا كان هناك أكثر من 99 مستخدم، نضيف زر "الباقي"
        if len(users) > MAX_DISPLAY:
            keyboard.append([InlineKeyboardButton("📋 بقية المستخدمين", callback_data="send_remaining_users")])
    else:
        keyboard.append([InlineKeyboardButton("🚫 لا يوجد مستخدمين حتى الآن", callback_data="none")])
        keyboard.append([InlineKeyboardButton("🔄 تحديث", callback_data="refresh_panel")])

    markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(text, reply_markup=markup)
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=markup)


# ----------------------------
async def refresh_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != OWNER_ID:
        return await query.message.reply_text("❌ هذا الأمر مخصص للمالك فقط.")

    # إعادة عرض لوحة التحكم
    await panel(update, context)



# =================== بناء أزرار المواد ===================
GRADE_NAMES = {
    "reyad": "رياض الأطفال",
    "grade1": "الصف الأول",
    "grade2": "الصف الثاني",
    "grade3": "الصف الثالث",
    "grade4": "الصف الرابع",
    "grade5": "الصف الخامس",
    "grade6": "الصف السادس",
    "grade7": "الصف السابع",
    "grade8": "الصف الثامن",
    "grade9": "الصف التاسع",
    "grade10": "الصف العاشر",
    "grade11_lit": "الصف الحادي عشر أدبي",
    "grade11_sci": "الصف الحادي عشر علمي",
    "grade12_lit": "الصف الثاني عشر أدبي",
    "grade12_sci": "الصف الثاني عشر علمي",
    "grade6_rel": "الصف السادس (المعهد الديني)",
    "grade7_rel": "الصف السابع (المعهد الديني)",
    "grade8_rel": "الصف الثامن (المعهد الديني)",
    "grade9_rel": "الصف التاسع (المعهد الديني)",
    "grade10_rel": "الصف العاشر (المعهد الديني)",
    "grade11_rel": "الصف الحادي عشر (المعهد الديني)",
    "grade12_rel": "الصف الصف الثاني عشر (المعهد الديني)",
    "private_school1": "التربية الخاصة",
    "private_school2": "التربية الخاصة",
    "private_school3": "التربية الخاصة",
    "private_school4": "التربية الخاصة",
    "grade10_private": "الصف العاشر (التربية الخاصة)",
    "grade11_private": "الصف الحادي عشر (التربية الخاصة)",
    "grade12_private": "الصف الثاني عشر (التربية الخاصة)"

}


def get_private_grade_name(school_key, grade):
    mapping = {
        "private_school1": ["grade6","grade7","grade8","grade9"],
        "private_school2": ["grade6","grade7","grade8","grade9"],
        "private_school3": ["grade6","grade7","grade8","grade9"],
        "private_school4": ["grade10","grade11","grade12"]
    }
    names = {
        "private_school1": ["الصف السادس", "الصف السابع", "الصف الثامن", "الصف التاسع"],
        "private_school2": ["الصف السادس", "الصف السابع", "الصف الثامن", "الصف التاسع"],
        "private_school3": ["الصف السادس", "الصف السابع", "الصف الثامن", "الصف التاسع"],
        "private_school4": ["الصف العاشر", "الصف الحادي عشر", "الصف الثاني عشر"]
    }
    try:
        index = mapping[school_key].index(grade)
        return names[school_key][index]
    except:
        return grade


# =================== بناء كيبورد المواد ===================
def build_subject_keyboard(materials, semester, grade):
    if not materials:
        # لو ما فيش مواد نعرض رسالة فقط
        keyboard = [
            [InlineKeyboardButton("🔙 رجوع", callback_data=f"{semester}|{grade}")],
            [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)

    # استخدام index مع "subj_" لتجنب تجاوز 64 حرف
    buttons = [
        InlineKeyboardButton(
            f"{subject}",
            callback_data=f"{semester}|{grade}|subj_{i}"  # <--- هنا
        ) for i, subject in enumerate(materials.keys())
    ]

    # ترتيب الزرارين في كل صف
    keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return add_nav_buttons(keyboard, back_callback=(f"{semester}|religious" if "rel" in grade else (f"{semester}|private" if "private_school" in grade else f"{semester}|general")))




# =================== إرسال الملف ===================
async def send_file(update, context, file_url, subject, back_data, grade):
    grade_name = GRADE_NAMES.get(grade, grade)
    

    # 🟢 لو المادة فيها أقسام فرعية (dict)
    if isinstance(file_url, dict):
        keyboard = []
        for i, (name, link) in enumerate(file_url.items()):
            keyboard.append([
                InlineKeyboardButton(
                    name,
                    callback_data=f"{back_data}|{subject}|subsec_{i}"

                )
            ])

        keyboard.append([
            InlineKeyboardButton("🔙 رجوع", callback_data=back_data),
            InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")
        ])
        markup = InlineKeyboardMarkup(keyboard)

        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"📑 اختر القسم في مادة {subject}:",
            reply_markup=markup
        )
        return


    # 🟢 لو القيمة str (لينك مباشر أو ID)
    if not file_url or str(file_url).strip() == "":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data=back_data)],
            [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
        ])
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"⚠️ الملف '{subject}' غير متوفر حالياً.",
            reply_markup=markup
        )
        return

    # محاولة إرسال الملف
    keyboard = add_nav_buttons([], back_callback=back_data)
    try:
        await context.bot.send_document(
            chat_id=update.effective_chat.id,
            document=file_url,
            caption=f"📑 {grade_name}\n📄 {subject}",
            reply_markup=keyboard
        )
    except Exception:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"❌ الملف '{subject}' غير متوفر حالياً.",
            reply_markup=keyboard
        )



# =================== دوال البوت ===================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    is_member = await check_subscription(user_id, context)
    first_name = update.message.from_user.first_name
    cur.execute("INSERT OR IGNORE INTO users(user_id, first_name) VALUES (?, ?)", (user_id, first_name))
    conn.commit()


    if not is_member:
        keyboard = [
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")],
            [InlineKeyboardButton("📢 انضم للقناة", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")]
        ]
        await update.message.reply_text(
            f"✨ أهلاً وسهلاً {update.message.from_user.first_name}!\n❌ يجب عليك الاشتراك في القناة لاستخدام البوت:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    await update.message.reply_text(
        f"✨ أهلاً وسهلاً {update.message.from_user.first_name}!\n🏠 القائمة الرئيسية:",
        reply_markup=main_menu()
    )

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    is_member = await check_subscription(user_id, context)

    if not is_member:
        keyboard = [
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")],
            [InlineKeyboardButton("📢 انضم للقناة", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")]
        ]
        await update.message.reply_text(
            "❌ يجب الاشتراك في القناة لاستخدام البوت:", 
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    keyboard = [[InlineKeyboardButton("📩 راسل المطور", url=DEVELOPER_LINK)]]
    await update.message.reply_text(
        "👨‍💻 مرحباً بك!\nيمكنك التواصل مع المطور مباشرة:", 
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# دالة الحذف
# دالة الحذف
# async def delete_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     user_id = update.effective_user.id
#     is_member = await check_subscription(user_id, context)

#     if not is_member:
#         keyboard = [
#             [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")],
#             [InlineKeyboardButton("📢 انضم للقناة", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")]
#         ]
#         await update.message.reply_text(
#             "❌ يجب الاشتراك في القناة لاستخدام البوت:", 
#             reply_markup=InlineKeyboardMarkup(keyboard)
#         )
#         return

#     try:
#         # 🗑️ مسح كل البيانات
#         cur.execute("DROP TABLE IF EXISTS users")
#         cur.execute("DROP TABLE IF EXISTS messages")

#         # 🔄 إعادة إنشاء الجداول
#         cur.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             user_id INTEGER PRIMARY KEY,
#             first_name TEXT
#         )
#         """)
#         cur.execute("""
#         CREATE TABLE IF NOT EXISTS messages (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             user_id INTEGER,
#             message TEXT,
#             from_owner INTEGER DEFAULT 0
#         )
#         """)
#         conn.commit()

#         # 🗑️ مسح كل الرسايل من المحادثة
#         chat_id = update.effective_chat.id
#         last_msg_id = update.message.message_id

#         for msg_id in range(last_msg_id, 0, -1):  # من آخر رسالة لأول رسالة
#             try:
#                 await context.bot.delete_message(chat_id=chat_id, message_id=msg_id)
#             except:
#                 pass  # ممكن رسالة قديمة جداً أو مش متاحة للحذف

#         # ✅ رسالة تأكيد بعد التنظيف
#         await context.bot.send_message(
#             chat_id=chat_id,
#             text="✅ تم حذف جميع بيانات ورسائل البوت.\nالآن البوت رجع كأنه جديد 🤍",
#         )

#     except Exception as e:
#         await update.message.reply_text(f"⚠️ حصل خطأ أثناء الحذف: {e}")



# 


# async def reply_keyboard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     text = update.message.text
#     if text == "🏠 القائمة الرئيسية":
#         await update.message.reply_text("🏠 القائمة الرئيسية:", reply_markup=main_menu())
#     elif text == "👨‍💻 تواصل مع المطور":
#         await contact(update, context)


# دالة /help
async def bot_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    is_member = await check_subscription(user_id, context)

    if not is_member:
        keyboard = [
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")],
            [InlineKeyboardButton("📢 انضم للقناة", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")]
        ]
        await update.message.reply_text(
            "❌ يجب الاشتراك في القناة لاستخدام البوت:", 
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    help_text = """
👋 السلام عليكم ورحمة الله وبركاته

📚 أهلاً وسهلاً بكم في **بوت الكتب والمذكرات بدولة الكويت** 🇰🇼

🔹 البوت مخصص لطلبة **التعليم العام** و **التعليم الديني**  
🔹 يوفر لكم الوصول إلى المذكرات والكتب بسهولة وسرعة ⚡

📩 في حال وجود أي مشكلة أو لطرح اقتراحاتكم يمكنكم التواصل مع المطور:  
👉 @MHDESIGN_bot

نتمنى لكم تجربة ممتعة وموفّقة 🌟

"""
    await update.message.reply_text(help_text)


# =================== التعامل مع الأزرار ===================
# =================== التعامل مع الأزرار ===================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    # # ✅ أضف هنا زر تحديث لوحة التحكم
    if data == "refresh_panel":
        from __main__ import refresh_panel  # لو في نفس الملف
        await refresh_panel(update, context)
        return

    # تابع باقي الكود: التحقق من الاشتراك، main_menu، وغيرها
    ...


    async def subscription_keyboard():
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 اشترك الآن", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")],
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_join")]
        ])

    # التحقق من الاشتراك
    if data != "check_join" and not await check_subscription(user_id, context):
        try:
            await query.edit_message_text("❌ يجب الاشتراك في القناة لاستخدام البوت:", reply_markup=await subscription_keyboard())
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id,
                                           text="❌ يجب الاشتراك في القناة لاستخدام البوت:",
                                           reply_markup=await subscription_keyboard())
        return

    # زر تحقق الاشتراك
    if data == "check_join":
        if await check_subscription(user_id, context):
            await query.edit_message_text("✅ تم التحقق! أنت مشترك في القناة.", reply_markup=main_menu())
        else:
            await query.edit_message_text("❌ لا تزال غير مشترك. اشترك أولاً ثم اضغط تحقق من الاشتراك:", reply_markup=await subscription_keyboard())
        return

    if data.startswith("reply_"):
          from ددوال import handle_reply_button
          await handle_reply_button(update, context)
          return

    # القائمة الرئيسية
    if data == "main_menu":
        try:
            await query.edit_message_text("🏠 القائمة الرئيسية:", reply_markup=main_menu())
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text="🏠 القائمة الرئيسية:", reply_markup=main_menu())
        return

    # المذكرات المفيدة
    if data == "useful_books":
        text = "📝 اختر المذكرة المفيدة:"
        markup = build_useful_books_keyboard()
        try:
            await query.edit_message_text(text=text, reply_markup=markup)
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text=text, reply_markup=markup)
        return

    if data.startswith("useful|"):
            index = int(data.split("|")[1])  # الرقم اللي اخترناه في الكيبورد
            book_name = list(useful_books.keys())[index]
            file_url = useful_books[book_name]

            if not file_url or file_url.strip() == "":
                markup = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 رجوع", callback_data="useful_books")],
                    [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                ])
                await context.bot.send_message(chat_id=query.message.chat_id,
                                               text=f"⚠️ الملف '{book_name}' غير متوفر حالياً.",
                                               reply_markup=markup)
                return

            nav_markup = add_nav_buttons([], back_callback="useful_books")
            await context.bot.send_document(chat_id=update.effective_chat.id,
                                            document=file_url,
                                            caption=f"📄 {book_name}",
                                            reply_markup=nav_markup)
            return


    # القنوات الأخرى
    if data == "other_channels":
        markup = other_channels_menu()
        try:
            await query.edit_message_text(text="📢 القنوات الأخرى:", reply_markup=markup)
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text="📢 القنوات الأخرى:", reply_markup=markup)
        return

    # تواصل مع المطور أو المشرفين
    if data == "contact_admins":
        keyboard = [
        [InlineKeyboardButton("🛠️ مطور البوت", url=DEVELOPER_LINK)],
        [InlineKeyboardButton("مشرف  👨‍💼1 ", url="https://t.me/md_nam")],
        [InlineKeyboardButton("👩‍🏫 معلمة لغة إنجليزية (تأسيس - إبتدائي - متوسط) ", url="https://t.me/AmanyRefat")],
        
        ]
        markup = add_nav_buttons(keyboard, back_callback="main_menu")
        try:
            await query.edit_message_text("✉️ يمكنك التواصل مع المشرفين عبر الروابط التالية:", reply_markup=markup)
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text="✉️ يمكنك التواصل مع المشرفين عبر الروابط التالية:", reply_markup=markup)
        return

    # الفصل الدراسي
    if data in ["curriculum", "first_semester", "second_semester"]:
        if data == "curriculum":
            markup = curriculum_menu()
            text = "📚 اختر الفصل الدراسي:"
        else:
            markup = semester_menu(data)
            text = "📚 اختر الصف الدراسي:"
        try:
            await query.edit_message_text(text=text, reply_markup=markup)
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text=text, reply_markup=markup)
        return

    # الصفوف والمواد
    if "|" in data:
        parts = data.split("|")
        sem = parts[0]
        selection = parts[1]
                # 🟢 لو الضغط كان على مدرسة خاصة (يظهر صفوف سادس/سابع)
        # --- تعامل كامل مع مدارس التربية الخاصة (private_school) ---
        # ترتيب الحلات: 4 أجزاء (اختيار مادة subj) -> 3 أجزاء (اختيار صف grade6/grade7) -> 2 أجزاء (عرض قائمة الصفوف)
        if selection.startswith("private_school"):
            school_key = selection  # "private_school1" ..
            
            # حالة: اختيار مادة داخل مدرسة خاصة: sem|private_schoolX|gradeY|subj_N
            if len(parts) == 4:
                grade = parts[2]           # grade6 أو grade7
                subj_key = parts[3]        # subj_0 ...
                print(f"[DEBUG] private_school - subject click: {parts}")  # للدِباگ في الكونسول

                materials_dict = first_semester_materials if sem == "first_semester" else second_semester_materials
                grade_materials = materials_dict.get(school_key, {}).get(grade, {})

                try:
                    index = int(subj_key.replace("subj_", ""))
                    subject = list(grade_materials.keys())[index]
                    file_url = grade_materials[subject]
                except Exception as e:
                    print(f"[ERROR] failed to resolve subject: {e}")
                    subject, file_url = None, None

                if not file_url or str(file_url).strip() == "":
                    markup = InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔙 رجوع", callback_data=f"{sem}|{school_key}|{grade}")],
                        [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                    ])
                    await context.bot.send_message(
                        chat_id=query.message.chat_id,
                        text=f"⚠️ الملف '{subject}' غير متوفر حالياً.",
                        reply_markup=markup
                    )
                    return

                await send_file(
                    update,
                    context,
                    file_url,
                    subject,
                    back_data=f"{sem}|{school_key}|{grade}",
                    grade=grade
                )
                return

            # حالة: اختيار صف (سادس/سابع) داخل مدرسة خاصة: sem|private_schoolX|gradeY
            if len(parts) == 3:
                grade = parts[2]
                print(f"[DEBUG] private_school - grade selected: {parts}")  # للدِباگ في الكونسول

                materials_dict = first_semester_materials if sem == "first_semester" else second_semester_materials
                # **هنا نفترض أن materials.py لهيكل كل مدرسة يحتوي keys لِـ "grade6" و "grade7"**
                grade_materials = materials_dict.get(school_key, {}).get(grade, {})

                if not grade_materials:
                    # لو مفيش مواد للصف ده نظهر رسالة
                    markup = InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔙 رجوع", callback_data=f"{sem}|{school_key}")],
                        [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                    ])
                    await context.bot.send_message(
                        chat_id=query.message.chat_id,
                        text=f"⚠️ لا توجد مواد للمدرسة {school_key} في {grade}.",
                        reply_markup=markup
                    )
                    return

                buttons = [
                    InlineKeyboardButton(
                        subject,
                        callback_data=f"{sem}|{school_key}|{grade}|subj_{i}"
                    )
                    for i, subject in enumerate(grade_materials.keys())
                ]

                # ترتيب الزرين في كل صف
                keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]


                markup = add_nav_buttons(keyboard, back_callback=f"{sem}|{school_key}")
                grade_name = get_private_grade_name(school_key, grade)
                text = f"📚 اختر المادة ({grade_name}):"

                try:
                    await query.edit_message_text(f"📚 اختر المادة ({grade_name}):", reply_markup=markup)
                except telegram.error.BadRequest:
                    # لو نفس المحتوى أو تيليجرام رفض التعديل نرسل رسالة جديدة بدل التعديل
                    await context.bot.send_message(chat_id=query.message.chat_id, text=f"📚 اختر المادة ({grade_name}):", reply_markup=markup)
                return

            # حالة: أول نقرة على اسم المدرسة الخاصة (عرض صفوف: سادس/سابع) -> sem|private_schoolX
            # len(parts) == 2
            markup = private_school_grades_menu(school_key, sem)
            try:
                await query.edit_message_text("🏫 اختر الصف:", reply_markup=markup)
            except telegram.error.BadRequest:
                await context.bot.send_message(chat_id=query.message.chat_id, text="🏫 اختر الصف:", reply_markup=markup)
            return
        # --- نهاية تعامل التربية الخاصة ---



        # 🟢 لو فيه قسم فرعي (مثال: sem|grade1|اللغة العربية|subsec_0)
        if len(parts) == 4:
            sem, grade, subject, subsection_key = parts
            materials_dict = first_semester_materials if sem == "first_semester" else second_semester_materials

            subsections = list(materials_dict[grade][subject].items())
            try:
                index = int(subsection_key.replace("subsec_", ""))
                subsection, file_url = subsections[index]
            except:
                subsection, file_url = None, None

            if not subsection or not file_url or str(file_url).strip() == "":
                markup = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 رجوع", callback_data=f"{sem}|{grade}")],
                    [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                ])
                await context.bot.send_message(
                    chat_id=query.message.chat_id,
                    text=f"⚠️ الملف غير متوفر حالياً.",
                    reply_markup=markup
                )
                return

            await send_file(update, context, file_url, subsection, f"{sem}|{grade}", grade)
            return


        

        # القوائم حسب النوع
        if selection in ["religious", "general", "private"]:
            menus = {
                "religious": religious_institute_menu,
                "general": general_education_menu,
                "private": private_education_menu
            }
            text = "📚 اختر الصف:" if selection != "private" else "🏫 اختر الصف في التربية الخاصة:"
            markup = menus[selection](sem)
            await query.edit_message_text(text=text, reply_markup=markup)
            return

        # الصفوف
        grade = selection
        materials_dict = first_semester_materials if sem == "first_semester" else second_semester_materials
        grade_materials = materials_dict.get(grade, {})

        # ===== التعامل مع اختيار المادة =====
        subject = None
        # إذا تم اختيار مادة مباشرة
        if len(parts) == 3:
            subject_key = parts[2]
            subject = None
            if subject_key.startswith("subj_"):
                try:
                    index = int(subject_key.replace("subj_", ""))
                    subject = list(grade_materials.keys())[index]
                except:
                    subject = None
            else:
                # fallback لو حصل أي شيء غريب
                subject = grade_materials.get(subject_key)

            if not subject:
                # المادة غير موجودة
                markup = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 رجوع", callback_data=f"{sem}|{grade}")],
                    [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                ])
                await context.bot.send_message(
                    chat_id=query.message.chat_id,
                    text=f"⚠️ الملف غير متوفر حالياً.",
                    reply_markup=markup
                )
                return

            file_url = grade_materials.get(subject)
            await send_file(
                update,
                context,
                file_url,
                subject,
                back_data=f"{sem}|{grade}",
                grade=grade
            )
            return


        # إذا تم اختيار مادة
        if subject:
            file_url = grade_materials.get(subject)
            if not file_url or file_url.strip() == "":
                markup = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 رجوع", callback_data=f"{sem}|{grade}")],
                    [InlineKeyboardButton("🏠 الرئيسية", callback_data="main_menu")]
                ])
                await context.bot.send_message(chat_id=query.message.chat_id,
                                               text=f"⚠️ الملف '{subject}' غير متوفر حالياً.",
                                               reply_markup=markup)
                return
            await send_file(update, context, file_url, subject, back_data=f"{sem}|{grade}", grade=grade)
            return

        # إذا لم يتم اختيار مادة بعد، نعرض المواد
        keyboard = build_subject_keyboard(grade_materials, sem, grade)
        grade_name = GRADE_NAMES.get(grade, grade)
            # النص اللي هيتعرض فوق أزرار المواد
        text = f"📚 اختر المادة ({grade_name}):"
        text = f"📑 مواد {grade_name}:"
        try:
            await query.edit_message_text(text=text, reply_markup=keyboard)
        except telegram.error.BadRequest:
            await context.bot.send_message(chat_id=query.message.chat_id, text=text, reply_markup=keyboard)


# =================== أوامر البوت ===================
async def setup_commands(app):
    commands = [BotCommand("start", "فتح البوت"), BotCommand("contact", "تواصل مع المطور"),BotCommand("panel", "لوحة التحكم (للمالك فقط)"),BotCommand("help", "معلومات البوت") ]

    await app.bot.set_my_commands(commands)

# =================== تشغيل البوت ===================
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("contact", contact))
# app.add_handler(CommandHandler("delete", delete_data))
app.add_handler(CommandHandler("panel", panel))
app.add_handler(CommandHandler("help", bot_help))
app.add_handler(CallbackQueryHandler(button_handler))
app.add_handler(CallbackQueryHandler(refresh_panel, pattern="refresh_panel"))
app.add_handler(CallbackQueryHandler(send_remaining_users, pattern="send_remaining_users"))
app.add_handler(MessageHandler(filters.Chat(OWNER_ID), handle_text_message))
app.add_handler(MessageHandler(filters.Chat(OWNER_ID), handle_reply_button))
app.add_handler(MessageHandler(filters.ALL & ~filters.Chat(OWNER_ID) & ~filters.COMMAND, forward_to_owner))
app.post_init = setup_commands

print("🤖 Bot is running...")
app.run_polling()



