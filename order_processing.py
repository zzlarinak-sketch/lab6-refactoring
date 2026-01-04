# Константы
DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21
ORDER_ID_SUFFIX = "X"

# Константы для скидок
COUPON_DISCOUNTS = {
    "SAVE10": {"type": "percentage", "value": 0.10},
    "SAVE20": {"type": "tiered", "threshold": 200, "above": 0.20, "below": 0.05},
    "VIP": {"type": "fixed", "value": 50, "min_total": 100, "fallback": 10}
}


def parse_request(request: dict):
    """Извлекает данные из запроса."""
    user_id = request.get("user_id")
    items = request.get("items")
    coupon = request.get("coupon")
    currency = request.get("currency")
    return user_id, items, coupon, currency


def validate_request(user_id, items, currency):
    """Проверяет корректность входных данных."""
    if user_id is None:
        raise ValueError("user_id is required")
    if items is None:
        raise ValueError("items is required")
    
    if currency is None:
        currency = DEFAULT_CURRENCY
    
    if type(items) is not list:
        raise ValueError("items must be a list")
    if len(items) == 0:
        raise ValueError("items must not be empty")
    
    return currency


def validate_items(items):
    """Проверяет корректность элементов заказа."""
    for item in items:
        if "price" not in item or "qty" not in item:
            raise ValueError("item must have price and qty")
        if item["price"] <= 0:
            raise ValueError("price must be positive")
        if item["qty"] <= 0:
            raise ValueError("qty must be positive")


def calculate_subtotal(items):
    """Вычисляет общую стоимость товаров."""
    subtotal = 0
    for item in items:
        subtotal = subtotal + item["price"] * item["qty"]
    return subtotal


def calculate_discount(coupon, subtotal):
    """Вычисляет размер скидки по купону."""
    if coupon is None or coupon == "":
        return 0
    
    if coupon not in COUPON_DISCOUNTS:
        raise ValueError("unknown coupon")
    
    discount_info = COUPON_DISCOUNTS[coupon]
    discount_type = discount_info["type"]
    
    if discount_type == "percentage":
        return int(subtotal * discount_info["value"])
    
    elif discount_type == "tiered":
        if subtotal >= discount_info["threshold"]:
            return int(subtotal * discount_info["above"])
        else:
            return int(subtotal * discount_info["below"])
    
    elif discount_type == "fixed":
        if subtotal >= discount_info.get("min_total", 0):
            return discount_info["value"]
        else:
            return discount_info.get("fallback", 0)
    
    return 0


def calculate_tax(amount):
    """Вычисляет налог."""
    return int(amount * TAX_RATE)


def generate_order_id(user_id, items_count):
    """Генерирует идентификатор заказа."""
    return str(user_id) + "-" + str(items_count) + "-" + ORDER_ID_SUFFIX


def process_checkout(request: dict) -> dict:
    """Основная функция обработки заказа."""
    # 1. Парсинг запроса
    user_id, items, coupon, currency = parse_request(request)
    
    # 2. Валидация
    currency = validate_request(user_id, items, currency)
    validate_items(items)
    
    # 3. Расчеты
    subtotal = calculate_subtotal(items)
    discount = calculate_discount(coupon, subtotal)
    
    total_after_discount = subtotal - discount
    if total_after_discount < 0:
        total_after_discount = 0
    
    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax
    
    # 4. Формирование результата
    order_id = generate_order_id(user_id, len(items))
    
    return {
        "order_id": order_id,
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }
