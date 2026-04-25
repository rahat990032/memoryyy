"""Order processing logic for checkout."""

import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import List
from models import Order, CheckoutRequest


def generate_order_id() -> str:
    """
    Generate a unique order ID.
    
    Returns:
        Unique order ID string
    """
    return f"ORD-{uuid.uuid4().hex[:12].upper()}"


def calculate_total(items: List[dict]) -> float:
    """
    Calculate total amount from cart items.
    
    Args:
        items: List of cart items with price and quantity
        
    Returns:
        Total amount as float
    """
    total = 0.0
    for item in items:
        price = item.get('price', 0)
        quantity = item.get('quantity', 1)
        total += price * quantity
    return total


def create_order(
    customer_name: str,
    customer_email: str,
    customer_phone: str,
    delivery_address: str,
    payment_method: str,
    delivery_method: str,
    items: List[dict],
    total_amount: float
) -> Order:
    """
    Create a new order object with validated data.
    
    Args:
        customer_name: Customer's name
        customer_email: Customer's email
        customer_phone: Customer's phone
        delivery_address: Delivery address
        payment_method: Payment method ("card" or "crypto")
        delivery_method: Delivery method ("sdek" or "ozon")
        items: List of cart items
        total_amount: Total order amount
        
    Returns:
        Order object with unique ID and pending status
    """
    order = Order(
        id=generate_order_id(),
        customer_name=customer_name,
        customer_email=customer_email,
        customer_phone=customer_phone,
        delivery_address=delivery_address,
        payment_method=payment_method,
        delivery_method=delivery_method,
        items=items,
        total_amount=total_amount,
        status="pending",
        created_at=datetime.now()
    )
    return order


def save_order(order: Order) -> Order:
    """
    Save order to persistent storage (JSON file).
    
    Args:
        order: Order object to save
        
    Returns:
        Saved order object
    """
    orders_dir = Path(__file__).parent / "data"
    orders_dir.mkdir(exist_ok=True)
    
    orders_file = orders_dir / "orders.json"
    
    # Load existing orders
    orders = []
    if orders_file.exists():
        with open(orders_file, 'r') as f:
            orders = json.load(f)
    
    # Add new order
    order_dict = {
        'id': order.id,
        'customer_name': order.customer_name,
        'customer_email': order.customer_email,
        'customer_phone': order.customer_phone,
        'delivery_address': order.delivery_address,
        'payment_method': order.payment_method,
        'delivery_method': order.delivery_method,
        'items': order.items,
        'total_amount': order.total_amount,
        'status': order.status,
        'created_at': order.created_at.isoformat()
    }
    orders.append(order_dict)
    
    # Save orders
    with open(orders_file, 'w') as f:
        json.dump(orders, f, indent=2)
    
    return order


def process_checkout(checkout_data: CheckoutRequest, products: List) -> dict:
    """
    Process checkout request with complete validation.
    
    Args:
        checkout_data: CheckoutRequest object with all order details
        products: List of available products
        
    Returns:
        dict: Response with success status and order details or error message
    """
    # Validate cart items exist and are in stock
    for item in checkout_data.items:
        product_id = item.get('product_id')
        size = item.get('size')
        
        # Find product
        product = next((p for p in products if p.id == product_id), None)
        
        if product is None:
            return {
                'success': False,
                'error': f'Product {product_id} not found'
            }
        
        if not product.in_stock:
            return {
                'success': False,
                'error': f'Product {product.name} is out of stock'
            }
        
        if size not in product.sizes:
            return {
                'success': False,
                'error': f'Size {size} not available'
            }
    
    # Validate payment method
    if checkout_data.payment_method not in ["card", "crypto"]:
        return {
            'success': False,
            'error': 'Invalid payment method'
        }
    
    # Validate delivery method
    if checkout_data.delivery_method not in ["cdek"]:
        return {
            'success': False,
            'error': 'Invalid delivery method'
        }
    
    # Calculate total amount
    total_amount = calculate_total(checkout_data.items)
    
    # Create order (wrap in try-catch for validation errors)
    try:
        order = create_order(
            customer_name=checkout_data.name,
            customer_email=checkout_data.email,
            customer_phone=checkout_data.phone,
            delivery_address=checkout_data.address,
            payment_method=checkout_data.payment_method,
            delivery_method=checkout_data.delivery_method,
            items=checkout_data.items,
            total_amount=total_amount
        )
    except ValueError as e:
        return {
            'success': False,
            'error': str(e)
        }
    
    # Save order
    saved_order = save_order(order)
    
    # Return success response with all data needed for Telegram notification
    return {
        'success': True,
        'order_id': saved_order.id,
        'customer_name': saved_order.customer_name,
        'customer_email': saved_order.customer_email,
        'customer_phone': saved_order.customer_phone,
        'delivery_address': saved_order.delivery_address,
        'payment_method': saved_order.payment_method,
        'delivery_method': saved_order.delivery_method,
        'items': [
            {
                'name': item.get('product_name', ''),
                'size': item.get('size', ''),
                'quantity': item.get('quantity', 1),
                'price': item.get('price', 0)
            }
            for item in saved_order.items
        ],
        'total_amount': saved_order.total_amount,
        'message': 'Order placed successfully'
    }
