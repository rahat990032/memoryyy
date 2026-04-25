# Инструкция по интеграции платежей и доставки

## 🔥 Что уже работает

Сейчас на сайте:
- ✅ Форма оформления заказа с выбором оплаты (Карта/Крипта)
- ✅ Выбор доставки (СДЕК)
- ✅ Валидация всех полей
- ✅ Сохранение заказов в `clothing-website/data/orders.json`

## 💳 Интеграция оплаты

### Вариант 1: ЮKassa (Яндекс.Касса) - Рекомендуется для РФ

**Что нужно:**
1. Зарегистрироваться на https://yookassa.ru/
2. Получить `shopId` и `secretKey`
3. Установить библиотеку: `pip install yookassa`

**Код для app.py:**

```python
from yookassa import Configuration, Payment
import uuid

# Настройка ЮKassa
Configuration.account_id = 'ваш_shopId'
Configuration.secret_key = 'ваш_secretKey'

@app.route('/api/create-payment', methods=['POST'])
def create_payment():
    data = request.get_json()
    
    # Создаем платеж
    payment = Payment.create({
        "amount": {
            "value": str(data['total_amount']),
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": "https://ваш-сайт.ru/success"
        },
        "capture": True,
        "description": f"Заказ #{data['order_id']}"
    }, uuid.uuid4())
    
    return jsonify({
        'payment_url': payment.confirmation.confirmation_url,
        'payment_id': payment.id
    })
```

**Обновить JavaScript (index.html):**

```javascript
// После успешного создания заказа
const paymentResponse = await fetch('/api/create-payment', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        order_id: result.order_id,
        total_amount: result.total_amount
    })
});

const paymentData = await paymentResponse.json();

// Перенаправляем на страницу оплаты
window.location.href = paymentData.payment_url;
```

---

### Вариант 2: Криптовалюта (для "Крипта")

**Сервисы:**
- **CoinGate** - https://coingate.com/ (Bitcoin, Ethereum, USDT)
- **BTCPay Server** - https://btcpayserver.org/ (самохостинг)
- **Cryptomus** - https://cryptomus.com/ (для РФ)

**Пример с Cryptomus:**

```python
import requests

CRYPTOMUS_API_KEY = 'ваш_api_key'
CRYPTOMUS_MERCHANT_ID = 'ваш_merchant_id'

@app.route('/api/create-crypto-payment', methods=['POST'])
def create_crypto_payment():
    data = request.get_json()
    
    response = requests.post(
        'https://api.cryptomus.com/v1/payment',
        headers={
            'merchant': CRYPTOMUS_MERCHANT_ID,
            'sign': 'подпись_запроса'  # См. документацию
        },
        json={
            'amount': str(data['total_amount']),
            'currency': 'RUB',
            'order_id': data['order_id'],
            'url_return': 'https://ваш-сайт.ru/success',
            'url_callback': 'https://ваш-сайт.ru/api/crypto-webhook'
        }
    )
    
    return jsonify(response.json())
```

---

## 📦 Интеграция СДЕК

**Что нужно:**
1. Зарегистрироваться на https://www.cdek.ru/ru/integration
2. Получить `account` и `secure_password`
3. Установить: `pip install cdek-sdk`

**Код для app.py:**

```python
from cdek_sdk import Client

# Настройка СДЕК
cdek_client = Client(
    account='ваш_account',
    secure_password='ваш_secure_password',
    is_test=True  # False для продакшена
)

@app.route('/api/calculate-delivery', methods=['POST'])
def calculate_delivery():
    """Рассчитать стоимость доставки"""
    data = request.get_json()
    
    # Расчет стоимости
    tariff = cdek_client.calculate_tariff({
        'from_location': {
            'code': 44  # Код вашего города (Москва)
        },
        'to_location': {
            'postal_code': data['postal_code']  # Индекс клиента
        },
        'packages': [{
            'weight': 500,  # Вес в граммах
            'length': 30,
            'width': 20,
            'height': 10
        }]
    })
    
    return jsonify({
        'delivery_cost': tariff['total_sum'],
        'delivery_days': tariff['period_min']
    })

@app.route('/api/create-cdek-order', methods=['POST'])
def create_cdek_order():
    """Создать заказ в СДЕК"""
    data = request.get_json()
    
    order = cdek_client.create_order({
        'number': data['order_id'],
        'tariff_code': 136,  # Код тарифа (посылка склад-склад)
        'recipient': {
            'name': data['customer_name'],
            'phones': [{'number': data['customer_phone']}]
        },
        'from_location': {
            'code': 44  # Москва
        },
        'to_location': {
            'address': data['delivery_address']
        },
        'packages': [{
            'number': '1',
            'weight': 500,
            'length': 30,
            'width': 20,
            'height': 10
        }]
    })
    
    return jsonify({
        'cdek_order_uuid': order['entity']['uuid'],
        'tracking_number': order['entity']['cdek_number']
    })
```

---

## 🔄 Полный flow оформления заказа

### 1. Обновить submitCheckout в index.html:

```javascript
async function submitCheckout(e) {
  e.preventDefault();
  
  // ... валидация ...
  
  // 1. Создаем заказ
  const orderResponse = await fetch('/api/checkout', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(checkoutData)
  });
  
  const orderResult = await orderResponse.json();
  
  if (!orderResult.success) {
    alert('Ошибка: ' + orderResult.error);
    return;
  }
  
  // 2. Рассчитываем доставку
  const deliveryResponse = await fetch('/api/calculate-delivery', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      postal_code: extractPostalCode(checkoutData.address)
    })
  });
  
  const deliveryData = await deliveryResponse.json();
  
  // 3. Создаем платеж
  if (selectedPaymentMethod === 'card') {
    // ЮKassa
    const paymentResponse = await fetch('/api/create-payment', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        order_id: orderResult.order_id,
        total_amount: orderResult.total_amount + deliveryData.delivery_cost
      })
    });
    
    const paymentData = await paymentResponse.json();
    window.location.href = paymentData.payment_url;
    
  } else if (selectedPaymentMethod === 'crypto') {
    // Cryptomus
    const cryptoResponse = await fetch('/api/create-crypto-payment', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        order_id: orderResult.order_id,
        total_amount: orderResult.total_amount + deliveryData.delivery_cost
      })
    });
    
    const cryptoData = await cryptoResponse.json();
    window.location.href = cryptoData.payment_url;
  }
}
```

---

## 📝 Webhook для подтверждения оплаты

### ЮKassa webhook:

```python
@app.route('/api/yookassa-webhook', methods=['POST'])
def yookassa_webhook():
    """Обработка уведомлений от ЮKassa"""
    data = request.get_json()
    
    if data['event'] == 'payment.succeeded':
        order_id = data['object']['description'].split('#')[1]
        
        # Обновляем статус заказа
        update_order_status(order_id, 'paid')
        
        # Создаем заказ в СДЕК
        create_cdek_order_for_paid_order(order_id)
        
        # Отправляем email клиенту
        send_confirmation_email(order_id)
    
    return jsonify({'status': 'ok'})
```

---

## 🚀 Быстрый старт (минимальная интеграция)

Если нужно быстро запустить без API:

### 1. Telegram Bot для приема заказов:

```python
import telebot

bot = telebot.TeleBot('ваш_telegram_bot_token')
ADMIN_CHAT_ID = 'ваш_chat_id'

@app.route('/api/checkout', methods=['POST'])
def checkout():
    # ... существующий код создания заказа ...
    
    # Отправляем уведомление в Telegram
    message = f"""
🛍 Новый заказ #{order.id}

👤 Клиент: {order.customer_name}
📧 Email: {order.customer_email}
📱 Телефон: {order.customer_phone}
📍 Адрес: {order.delivery_address}

💳 Оплата: {order.payment_method}
📦 Доставка: СДЕК

💰 Сумма: {order.total_amount} ₽

Товары:
{format_items(order.items)}
    """
    
    bot.send_message(ADMIN_CHAT_ID, message)
    
    return jsonify(result)
```

### 2. Ручная обработка:
- Заказы сохраняются в `data/orders.json`
- Получаешь уведомление в Telegram
- Вручную выставляешь счет клиенту
- Вручную создаешь заказ в СДЕК через их сайт

---

## 💡 Рекомендации

1. **Для старта:** Telegram Bot + ручная обработка
2. **Для масштаба:** ЮKassa + СДЕК API
3. **Для крипты:** Cryptomus (работает в РФ)

## 📞 Контакты сервисов

- **ЮKassa:** https://yookassa.ru/ | support@yookassa.ru
- **Cryptomus:** https://cryptomus.com/ | support@cryptomus.com
- **СДЕК:** https://www.cdek.ru/ | 8-800-250-05-05

---

Нужна помощь с интеграцией? Пиши!
