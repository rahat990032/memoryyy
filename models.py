"""Data models for the clothing website."""

from dataclasses import dataclass
from typing import List
from datetime import datetime


@dataclass
class Product:
    """Product data model with validation."""
    id: str
    name: str
    price: float
    original_price: float
    images: List[str]
    sizes: List[str]
    category: str
    description: str
    in_stock: bool = True
    featured: bool = False
    created_at: datetime = None
    
    def __post_init__(self):
        """Validate product data after initialization."""
        if self.created_at is None:
            self.created_at = datetime.now()
        
        # Validate ID
        if not self.id or not isinstance(self.id, str):
            raise ValueError("Product ID must be a non-empty string")
        
        # Validate name
        if not isinstance(self.name, str) or len(self.name) < 3 or len(self.name) > 100:
            raise ValueError("Product name must be between 3 and 100 characters")
        
        # Validate price
        if not isinstance(self.price, (int, float)) or self.price <= 0:
            raise ValueError("Product price must be a positive number")
        
        # Validate images
        if not isinstance(self.images, list) or len(self.images) == 0:
            raise ValueError("Product must have at least one image URL")
        
        # Validate sizes
        if not isinstance(self.sizes, list) or len(self.sizes) == 0:
            raise ValueError("Product must have at least one size option")
        
        # Validate category
        valid_categories = ["T-Shirts", "Hoodies", "Jackets", "Pants", "Accessories"]
        if self.category not in valid_categories:
            raise ValueError(f"Product category must be one of {valid_categories}")


@dataclass
class CartItem:
    """Cart item data model with validation."""
    id: str
    product_id: str
    product_name: str
    product_image: str
    size: str
    quantity: int
    price: float
    added_at: datetime = None
    
    def __post_init__(self):
        """Validate cart item data after initialization."""
        if self.added_at is None:
            self.added_at = datetime.now()
        
        # Validate quantity
        if not isinstance(self.quantity, int) or self.quantity < 1 or self.quantity > 99:
            raise ValueError("Cart item quantity must be between 1 and 99")
        
        # Validate price
        if not isinstance(self.price, (int, float)) or self.price < 0:
            raise ValueError("Cart item price must be non-negative")
        
        # Validate required fields
        if not self.id or not self.product_id or not self.product_name:
            raise ValueError("Cart item must have id, product_id, and product_name")


@dataclass
class FilterState:
    """Filter state data model."""
    selected_categories: List[str]
    selected_sizes: List[str]
    min_price: float
    max_price: float
    sort_by: str = "PRICE_LOW_TO_HIGH"
    
    def __post_init__(self):
        """Validate filter state after initialization."""
        # Validate price range
        if not isinstance(self.min_price, (int, float)) or self.min_price < 0:
            raise ValueError("Minimum price must be non-negative")
        
        if not isinstance(self.max_price, (int, float)) or self.max_price < self.min_price:
            raise ValueError("Maximum price must be greater than or equal to minimum price")
        
        # Validate sort option
        valid_sort_options = ["PRICE_LOW_TO_HIGH", "PRICE_HIGH_TO_LOW", "NEWEST_FIRST", "NAME_A_TO_Z"]
        if self.sort_by not in valid_sort_options:
            raise ValueError(f"Sort option must be one of {valid_sort_options}")


@dataclass
class Order:
    """Order data model for checkout."""
    id: str
    customer_name: str
    customer_email: str
    customer_phone: str
    delivery_address: str
    payment_method: str
    delivery_method: str
    items: List[dict]
    total_amount: float
    status: str = "pending"
    created_at: datetime = None
    
    def __post_init__(self):
        """Validate order data after initialization."""
        if self.created_at is None:
            self.created_at = datetime.now()
        
        # Validate customer name
        if not isinstance(self.customer_name, str) or not self.customer_name.strip():
            raise ValueError("Customer name must be a non-empty string")
        
        # Validate customer email
        if not isinstance(self.customer_email, str) or not self.customer_email.strip():
            raise ValueError("Customer email must be a non-empty string")
        
        # Email format validation
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, self.customer_email):
            raise ValueError("Customer email must be a valid email format")
        
        # Validate customer phone
        if not isinstance(self.customer_phone, str) or not self.customer_phone.strip():
            raise ValueError("Customer phone must be a non-empty string")
        
        # Validate delivery address
        if not isinstance(self.delivery_address, str) or not self.delivery_address.strip():
            raise ValueError("Delivery address must be a non-empty string")
        
        # Validate payment method
        if self.payment_method not in ["card", "crypto"]:
            raise ValueError("Payment method must be either 'card' or 'crypto'")
        
        # Validate delivery method
        if self.delivery_method not in ["cdek"]:
            raise ValueError("Delivery method must be 'cdek'")
        
        # Validate items
        if not isinstance(self.items, list) or len(self.items) == 0:
            raise ValueError("Order must have at least one item")
        
        # Validate total amount
        if not isinstance(self.total_amount, (int, float)) or self.total_amount <= 0:
            raise ValueError("Total amount must be a positive number")


@dataclass
class CheckoutRequest:
    """Request payload for checkout API."""
    name: str
    email: str
    phone: str
    address: str
    payment_method: str
    delivery_method: str
    items: List[dict]
    
    def __post_init__(self):
        """Validate checkout request data after initialization."""
        # Validate name
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Name must be a non-empty string")
        
        # Validate email
        if not isinstance(self.email, str) or not self.email.strip():
            raise ValueError("Email must be a non-empty string")
        
        # Validate phone
        if not isinstance(self.phone, str) or not self.phone.strip():
            raise ValueError("Phone must be a non-empty string")
        
        # Validate address
        if not isinstance(self.address, str) or not self.address.strip():
            raise ValueError("Address must be a non-empty string")
        
        # Validate payment method
        if not isinstance(self.payment_method, str) or not self.payment_method:
            raise ValueError("Payment method must be selected")
        
        # Validate delivery method
        if not isinstance(self.delivery_method, str) or not self.delivery_method:
            raise ValueError("Delivery method must be selected")
        
        # Validate items
        if not isinstance(self.items, list) or len(self.items) == 0:
            raise ValueError("Items list must contain at least one item")
