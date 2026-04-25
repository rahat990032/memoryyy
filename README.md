# Clothing Website

A modern, high-end clothing e-commerce website with a black and white color scheme, sophisticated animations, and professional presentation.

## Project Structure

```
clothing-website/
├── static/          # Static assets (CSS, JS, images)
├── templates/       # HTML templates
├── data/           # Product data (JSON)
├── tests/          # Test files
├── models.py       # Data models (Product, CartItem, FilterState)
├── app.py          # Flask application
└── requirements.txt # Python dependencies
```

## Setup

1. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Run tests:
```bash
pytest tests/
```

## Data Models

### Product
- `id`: Unique product identifier
- `name`: Product name (3-100 characters)
- `price`: Current price (positive number)
- `original_price`: Original price before discount
- `images`: List of image URLs (at least one required)
- `sizes`: List of available sizes (at least one required)
- `category`: Product category (T-Shirts, Hoodies, Jackets, Pants, Accessories)
- `description`: Product description
- `in_stock`: Availability status
- `featured`: Featured product flag
- `created_at`: Creation timestamp

### CartItem
- `id`: Unique cart item identifier
- `product_id`: Reference to product
- `product_name`: Product name
- `product_image`: Product image URL
- `size`: Selected size
- `quantity`: Item quantity (1-99)
- `price`: Item price
- `added_at`: Timestamp when added to cart

### FilterState
- `selected_categories`: List of selected categories
- `selected_sizes`: List of selected sizes
- `min_price`: Minimum price filter
- `max_price`: Maximum price filter
- `sort_by`: Sort option (PRICE_LOW_TO_HIGH, PRICE_HIGH_TO_LOW, NEWEST_FIRST, NAME_A_TO_Z)

## API Endpoints

- `GET /` - Main page
- `GET /api/products` - Get all products
- `GET /api/products/<id>` - Get single product
- `POST /api/cart/validate` - Validate cart items

## Testing

The project includes both unit tests and property-based tests using pytest and hypothesis:

- **Property Test**: Validates unique product IDs across all products
- **Unit Tests**: Validate product data model constraints (ID, name, price, images, sizes, category)

Run tests with:
```bash
pytest tests/ -v
```
