import os
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes

# --- ROBLOX CONFIGURATION ---
BOT_TOKEN = "8871701897:AAGtgzAUDD-L7QzY6ZasViOQ6SW0VjO_ET4"
ADBLUEMEDIA_LOCKER_URL = "https://unlock-file.com/?318291f"

# Load this pool with your Robux Gift Cards, Gamepasses, or Private Server Links
ROBLOX_REWARD_POOL = ["ROBUX-PIN-1234", "ROBUX-PIN-5678", "ROBUX-PIN-9999"]
USED_USERS = set()  

@asynccontextmanager
async def lifespan(app: FastAPI):
    global tg_bot_app
    print("🤖 Initializing Roblox Bot Engine...")
    tg_bot_app = Application.builder().token(BOT_TOKEN).build()
    tg_bot_app.add_handler(CommandHandler("start", start_command))
    
    await tg_bot_app.initialize()
    await tg_bot_app.updater.start_polling()
    await tg_bot_app.start()
    print("🚀 Roblox Bot Server is fully live!")
    
    yield
    await tg_bot_app.updater.stop()
    await tg_bot_app.stop()
    await tg_bot_app.shutdown()

app = FastAPI(lifespan=lifespan)
tg_bot_app = None

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    personalized_url = f"{ADBLUEMEDIA_LOCKER_URL}&s1={user_id}"
    
    keyboard = [[InlineKeyboardButton("🔓 Complete Survey to Claim Reward", url=personalized_url)]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"👋 Welcome to the Roblox Reward Bot!\n\n"
        "To unlock your free Robux code or Private Server link, click the verification button below and complete one quick offer.\n\n"
        "As soon as you finish, your reward will drop directly into this chat instantly! 🎮",
        reply_markup=reply_markup
    )

@app.get("/adblue-postback")
async def adblue_postback(request: Request):
    user_id = request.query_params.get("user_id")
    payout = request.query_params.get("payout")
    
    if not user_id:
        return Response(content="Missing user_id parameter", status_code=400)
    
    if user_id in USED_USERS:
        print(f"⚠️ User {user_id} tried to claim a second reward.")
        return Response(content="DUP_USER", status_code=200)

    print(f"💰 Roblox Conversion! User: {user_id} generated a payout of ${payout}")

    if ROBLOX_REWARD_POOL:
        assigned_reward = ROBLOX_REWARD_POOL.pop(0) 
        USED_USERS.add(user_id)          
        
        success_message = (
            "🎉 **Verification Successful!**\n\n"
            "Thank you for completing the offer. Here is your Roblox reward:\n\n"
            f"🎁 **`{assigned_reward}`**\n\n"
            "Redeem your code on the official Roblox website or click the link to join!"
        )
        
        await tg_bot_app.bot.send_message(chat_id=int(user_id), text=success_message, parse_mode="Markdown")
        return Response(content="SUCCESS", status_code=200)
    else:
        error_message = "❌ Verification successful, but we just ran out of reward codes! Please contact support to claim manually."
        await tg_bot_app.bot.send_message(chat_id=int(user_id), text=error_message)
        return Response(content="NO_REWARDS", status_code=200)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
