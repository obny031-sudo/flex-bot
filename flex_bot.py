from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
import requests
import time

BOT_TOKEN = "8935073391:AAFdOOCcRpnCOUodw6hszNG_WFiwS71BJrQ"
WAIT_MINUTES = 4
user_states = {}

def _request(method, url, retries=3, **kwargs):
    for i in range(retries):
        try:
            return method(url, **kwargs)
        except:
            if i == retries - 1:
                raise
            time.sleep(2)

def _login(msisdn, password):
    url = "https://mobile.vodafone.com.eg/auth/realms/vf-realm/protocol/openid-connect/token"
    payload = {
        "grant_type":"password",
        "username":msisdn,
        "password":password,
        "client_id":"ana-vodafone-app",
        "client_secret":"ضع_القيم_الحقيقية_هنا",
        "scope":"openid"
    }
    headers = {
        'User-Agent':'okhttp/4.12.0',
        'Accept':'application/json',
        'Content-Type':'application/x-www-form-urlencoded',
        'clientId':'AnaVodafoneAndroid'
    }

    try:
        r = _request(requests.post, url, data=payload, headers=headers, timeout=20)
        data = r.json()
        token = data.get("access_token")
        if token:
            return True, token
    except:
        pass

    return False, "فشل تسجيل الدخول"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📱 تفعيل الباقة", callback_data="activate")],
        [InlineKeyboardButton("❌ إلغاء", callback_data="cancel")]
    ]

    await update.message.reply_text(
        "👋 أهلاً بك\nاختر:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id

    if query.data == "cancel":
        user_states.pop(uid, None)
        await query.edit_message_text("❌ تم الإلغاء")
        return

    if query.data == "activate":
        user_states[uid] = {"step":"number"}
        await query.edit_message_text("📞 ابعت رقم الموبايل:")

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text.strip()

    if uid not in user_states:
        await update.message.reply_text("ابدأ بـ /start")
        return

    state = user_states[uid]

    if state["step"] == "number":
        state["number"] = text
        state["step"] = "password"
        await update.message.reply_text("🔐 ابعت كلمة المرور:")
        return

    if state["step"] == "password":
        await update.message.reply_text("⏳ جاري التنفيذ...")
        ok, _ = _login(state["number"], text)

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔁 إعادة", callback_data="activate")]
        ])

        if ok:
            await update.message.reply_text("✅ تم التحقق", reply_markup=keyboard)
        else:
            await update.message.reply_text("❌ فشل أو غير مؤهل", reply_markup=keyboard)

        user_states.pop(uid, None)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messages))
    print("Flex Bot Started...")
    app.run_polling()

if __name__ == "__main__":
    main()
