"""Validation utilities for checkout process."""

import re
from typing import Tuple, List
from models import CheckoutRequest


def validate_payment_method(payment_method: str) -> bool:
    """
    Validate that payment method is one of the allowed options.
    
    Args:
        payment_method: Payment method string to validate
        
    Returns:
        True if payment_method is "card" or "crypto", False otherwise
    """
    return payment_method in ["card", "crypto"]


def validate_delivery_method(delivery_method: str) -> bool:
    """
    Validate that delivery method is one of the allowed options.
    
    Args:
        delivery_method: Delivery method string to validate
        
    Returns:
        True if delivery_method is "sdek" or "ozon", False otherwise
    """
    return delivery_method in ["sdek", "ozon"]


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email string to validate
        
    Returns:
        True if email matches valid format, False otherwise
    """
    if not email or not isinstance(email, str):
        return False
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email))


def validate_phone(phone: str) -> bool:
    """
    Validate phone format.
    
    Args:
        phone: Phone string to validate
        
    Returns:
        True if phone is non-empty string, False otherwise
    """
    return isinstance(phone, str) and bool(phone.strip())


def validate_checkout_data(checkout_data: CheckoutRequest) -> Tuple[bool, List[str]]:
    """
    Validate complete checkout data.
    
    Args:
        checkout_data: CheckoutRequest object to validate
        
    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []
    
    # Validate name
    if not checkout_data.name or not checkout_data.name.strip():
        errors.append("Name is required")
    
    # Validate email
    if not checkout_data.email or not checkout_data.email.strip():
        errors.append("Email is required")
    elif not validate_email(checkout_data.email):
        errors.append("Invalid email format")
    
    # Validate phone
    if not validate_phone(checkout_data.phone):
        errors.append("Phone is required")
    
    # Validate address
    if not checkout_data.address or not checkout_data.address.strip():
        errors.append("Address is required")
    
    # Validate payment method
    if not checkout_data.payment_method:
        errors.append("Payment method is required")
    elif not validate_payment_method(checkout_data.payment_method):
        errors.append("Invalid payment method")
    
    # Validate delivery method
    if not checkout_data.delivery_method:
        errors.append("Delivery method is required")
    elif not validate_delivery_method(checkout_data.delivery_method):
        errors.append("Invalid delivery method")
    
    # Validate cart items
    if not checkout_data.items or len(checkout_data.items) == 0:
        errors.append("Cart is empty")
    
    return (len(errors) == 0, errors)
