import os
import logging
import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from flask import Flask
from threading import Thread

# 1. Setup Logging (အမှားရှာရန်)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# 2. Flask Keep-Alive Server (Bot မအိပ်သွားအောင် ထိန်းထားခြင်း)
app = Flask(__name__)

@app.route('/')
def home():
    return "Life Coach Bot is Alive!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.start()

# 3. Configuration (Choreo မှာ ထည့်ရမည့် Keys များ)
# သတိပြုရန်: Code ထဲမှာ Key တိုက်ရိုက်မထည့်ပါနဲ့။ Environment Variables သုံးပါမယ်။
TELEGRAM_TOKEN = os.getenv("BOT_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOG_API_KEY")

# Gemini AI Setup
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Life Coach Persona System Prompt
SYSTEM_PROMPT = (
    "You are a wise, empathetic, and motivating Life Coach and Self-Development Assistant. "
    "Your goal is to help users improve their mindset, productivity, and emotional well-being. "
    "Give practical advice, stoic wisdom, and encouragement. "
    "Always answer in a supportive tone. "
    "If the user speaks Burmese, reply in Burmese. If English, reply in English."
)

# 4. Bot Functions
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "မင်္ဂလာပါ! ကျွန်တော်က မိတ်ဆွေရဲ့ Life Coach ပါ။ \n"
        "စိတ်ဓာတ်ကျနေလား? လမ်းပျောက်နေလား? ဒါမှမဟုတ် ကိုယ့်ကိုယ်ကို တိုးတက်ချင်လား? \n"
        "ကျွန်တော့်ကို ရင်ဖွင့်တိုင်ပင်နိုင်ပါတယ်ခင်ဗျာ။"
    )
    await update.message.reply_text(welcome_text)

async def chat_with_ai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    waiting_msg = await update.message.reply_text("🤔 စဉ်းစားနေပါတယ်...")

    try:
        # Construct the prompt with persona
        full_prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_message}\nLife Coach:"
        
        response = model.generate_content(full_prompt)
        bot_reply = response.text

        # Reply to user
        await context.bot.edit_message_text(chat_id=update.effective_chat.id, message_id=waiting_msg.message_id, text=bot_reply)

    except Exception as e:
        print(f"Error: {e}")
        await context.bot.edit_message_text(chat_id=update.effective_chat.id, message_id=waiting_msg.message_id, text="ခေတ္တ Error ဖြစ်နေပါသည်။ နောက်မှ ပြန်မေးပေးပါခင်ဗျာ။")

# 5. Main Execution
def main():
    if not TELEGRAM_TOKEN or not GOOGLE_API_KEY:
        print("Error: BOT_TOKEN or GOOG_API_KEY is missing!")
        return

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_with_ai))

    # Run Flask in background
    keep_alive()
    
    # Start Bot
    print("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()
