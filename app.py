"""Flask application for the clothing website."""

from flask import Flask, jsonify, render_template, request
import json
from pathlib import Path
from models import Product, CheckoutRequest
from order_processing import process_checkout
from datetime import datetime
import os
from dotenv import load_dotenv
import telebot
from pathlib import Path

# Load environment variables from .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

app = Flask(__name__)

# Configure static files
app.static_folder = 'static'
app.static_url_path = '/static'

# Telegram Bot Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

print(f"DEBUG: BOT_TOKEN = {BOT_TOKEN}")
print(f"DEBUG: CHAT_ID = {CHAT_ID}")

# Initialize bot if credentials are available
telegram_bot = None
if BOT_TOKEN and CHAT_ID:
    try:
        telegram_bot = telebot.TeleBot(BOT_TOKEN)
        print("✅ Telegram bot initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize Telegram bot: {e}")


def send_order_notification(order_data):
    """Send order notification to Telegram."""
    print(f"🔔 Attempting to send notification for order #{order_data.get('order_id', 'UNKNOWN')}")
    
    if not telegram_bot or not CHAT_ID:
        print("❌ Telegram bot not configured, skipping notification")
        app.logger.warning("Telegram bot not configured, skipping notification")
        return False
    
    try:
        # Format items
        items_text = ""
        for item in order_data['items']:
            items_text += f"🎽 {item['name']}\n"
            items_text += f"📏 Размер: {item['size']}\n"
            items_text += f"💰 {item['price']} ₽ x {item['quantity']}\n\n"
        
        # Payment method translation
        payment_methods = {
            'card': 'Банковская карта 💳',
            'crypto': 'Криптовалюта ₿'
        }
        payment_text = payment_methods.get(order_data.get('payment_method', ''), order_data.get('payment_method', 'Не указано'))
        
        # Delivery method translation
        delivery_methods = {
            'cdek': 'СДЕК 📦'
        }
        delivery_text = delivery_methods.get(order_data.get('delivery_method', ''), order_data.get('delivery_method', 'Не указано'))
        
        # Format message
        message = f"""
🛍 <b>Новый заказ #{order_data['order_id']}</b>

👤 <b>Клиент:</b> {order_data['customer_name']}
📱 <b>Телефон:</b> {order_data['customer_phone']}
📧 <b>Email:</b> {order_data['customer_email']}
📍 <b>Адрес:</b> {order_data['delivery_address']}

<b>Товары:</b>
{items_text}
💳 <b>Оплата:</b> {payment_text}
📦 <b>Доставка:</b> {delivery_text}

💵 <b>Итого:</b> {order_data['total_amount']} ₽

🕐 <b>Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
"""
        
        print(f"📤 Sending message to Telegram chat {CHAT_ID}")
        
        # Send message with timeout
        telegram_bot.send_message(
            CHAT_ID,
            message,
            parse_mode='HTML',
            timeout=5
        )
        
        print(f"✅ Order notification sent successfully to Telegram for order #{order_data['order_id']}")
        app.logger.info(f"Order notification sent to Telegram for order #{order_data['order_id']}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send Telegram notification: {e}")
        print("⚠️ This is normal in local development if Telegram API is blocked")
        print("⚠️ On production (Vercel, Railway, etc.) it will work fine")
        app.logger.error(f"Failed to send Telegram notification: {e}")
        return False


def load_products():
    """Load products from JSON file and validate them."""
    products_file = Path(__file__).parent / "data" / "products.json"
    
    with open(products_file, 'r') as f:
        products_data = json.load(f)
    
    products = []
    for product_data in products_data:
        try:
            # Convert created_at if present, otherwise use current time
            if 'created_at' in product_data:
                product_data['created_at'] = datetime.fromisoformat(product_data['created_at'])
            
            product = Product(**product_data)
            products.append(product)
        except ValueError as e:
            app.logger.error(f"Invalid product data: {e}")
            continue
    
    return products


# Load products at startup
PRODUCTS = load_products()


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/images/<path:filename>')
def serve_image(filename):
    """Serve images from the images folder."""
    from flask import send_from_directory
    return send_from_directory('images', filename)


@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products."""
    products_dict = [
        {
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'original_price': p.original_price,
            'images': p.images,
            'sizes': p.sizes,
            'category': p.category,
            'description': p.description,
            'in_stock': p.in_stock,
            'featured': p.featured,
            'created_at': p.created_at.isoformat()
        }
        for p in PRODUCTS
    ]
    return jsonify(products_dict)


@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID."""
    product = next((p for p in PRODUCTS if p.id == product_id), None)
    
    if product is None:
        return jsonify({'error': 'Product not found'}), 404
    
    product_dict = {
        'id': product.id,
        'name': product.name,
        'price': product.price,
        'original_price': product.original_price,
        'images': product.images,
        'sizes': product.sizes,
        'category': product.category,
        'description': product.description,
        'in_stock': product.in_stock,
        'featured': product.featured,
        'created_at': product.created_at.isoformat()
    }
    
    return jsonify(product_dict)


@app.route('/api/cart/validate', methods=['POST'])
def validate_cart():
    """Validate cart items before checkout."""
    cart_items = request.json.get('items', [])
    
    validation_errors = []
    
    for item in cart_items:
        product_id = item.get('product_id')
        size = item.get('size')
        quantity = item.get('quantity')
        
        # Find the product
        product = next((p for p in PRODUCTS if p.id == product_id), None)
        
        if product is None:
            validation_errors.append(f"Product {product_id} not found")
            continue
        
        # Validate size
        if size not in product.sizes:
            validation_errors.append(f"Size {size} not available for {product.name}")
        
        # Validate quantity
        if not isinstance(quantity, int) or quantity < 1 or quantity > 99:
            validation_errors.append(f"Invalid quantity for {product.name}")
        
        # Validate price
        if item.get('price') != product.price:
            validation_errors.append(f"Price mismatch for {product.name}")
    
    if validation_errors:
        return jsonify({'valid': False, 'errors': validation_errors}), 400
    
    return jsonify({'valid': True})


@app.route('/api/checkout', methods=['POST'])
def checkout():
    """Handle checkout request with payment and delivery validation."""
    try:
        # Parse request data
        try:
            data = request.get_json()
        except Exception:
            return jsonify({
                'success': False,
                'error': 'Invalid JSON data'
            }), 400
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Create checkout request object
        try:
            checkout_request = CheckoutRequest(
                name=data.get('name', ''),
                email=data.get('email', ''),
                phone=data.get('phone', ''),
                address=data.get('address', ''),
                payment_method=data.get('payment_method', ''),
                delivery_method=data.get('delivery_method', ''),
                items=data.get('items', [])
            )
        except ValueError as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 400
        
        # Process checkout
        result = process_checkout(checkout_request, PRODUCTS)
        
        if result['success']:
            # Send Telegram notification
            try:
                send_order_notification(result)
            except Exception as e:
                app.logger.error(f"Failed to send Telegram notification: {e}")
                # Don't fail the order if notification fails
            
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except ValueError as e:
        # Handle validation errors from Order model
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        app.logger.error(f"Checkout error: {e}")
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred'
        }), 500


if __name__ == '__main__':
    app.run(debug=True)
