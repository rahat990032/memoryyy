"""Test Telegram bot info."""

import os
from dotenv import load_dotenv
import telebot
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

print(f"BOT_TOKEN: {BOT_TOKEN}")
print(f"CHAT_ID: {CHAT_ID}")

if not BOT_TOKEN:
    print("❌ Bot token not found!")
    exit(1)

try:
    bot = telebot.TeleBot(BOT_TOKEN)
    print("✅ Bot initialized")
    
    # Get bot info
    me = bot.get_me()
    print(f"\n📱 Bot Info:")
    print(f"  Username: @{me.username}")
    print(f"  Name: {me.first_name}")
    print(f"  ID: {me.id}")
    
    # Try to get chat info
    if CHAT_ID:
        try:
            chat = bot.get_chat(CHAT_ID)
            print(f"\n💬 Chat Info:")
            print(f"  Type: {chat.type}")
            print(f"  ID: {chat.id}")
            if hasattr(chat, 'username'):
                print(f"  Username: @{chat.username}")
            if hasattr(chat, 'first_name'):
                print(f"  Name: {chat.first_name}")
        except Exception as e:
            print(f"\n❌ Cannot access chat {CHAT_ID}: {e}")
            print("\n⚠️ Возможные причины:")
            print("  1. Бот не добавлен в чат")
            print("  2. Пользователь не начал диалог с ботом (/start)")
            print("  3. Неправильный CHAT_ID")
    
except Exception as e:
    print(f"❌ Error: {e}")
