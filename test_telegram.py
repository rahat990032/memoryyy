"""Test Telegram bot notification."""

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

if not BOT_TOKEN or not CHAT_ID:
    print("❌ Bot credentials not found!")
    exit(1)

try:
    bot = telebot.TeleBot(BOT_TOKEN)
    print("✅ Bot initialized")
    
    message = """
🛍 <b>Тестовый заказ #TEST-001</b>

👤 <b>Клиент:</b> Тест Тестов
📱 <b>Телефон:</b> +7 999 123 45 67
📧 <b>Email:</b> test@test.com
📍 <b>Адрес:</b> Москва, ул. Тестовая, д. 1

<b>Товары:</b>
🎽 LAST MEMORY T-SHIRT
📏 Размер: M
💰 3990 ₽ x 1

💳 <b>Оплата:</b> Банковская карта 💳
📦 <b>Доставка:</b> СДЕК 📦

💵 <b>Итого:</b> 3990 ₽
"""
    
    print("📤 Sending test message...")
    bot.send_message(CHAT_ID, message, parse_mode='HTML')
    print("✅ Test message sent successfully!")
    
except Exception as e:
    print(f"❌ Error: {e}")
