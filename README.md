# Лабораторная работа 6 - Рефакторинг

## Задание
Улучшить код обработки заказов.

## Что было
Одна большая функция на 60 строк.

## Что сделано
1. Разбил на маленькие функции
2. Вынес числа в константы
3. Сделал словарь для скидок

## Новые функции
- parse_request - читает данные
- validate_request - проверяет данные
- validate_items - проверяет товары
- calculate_subtotal - считает сумму
- calculate_discount - считает скидку
- calculate_tax - считает налог
- generate_order_id - создает номер

## Константы
- DEFAULT_CURRENCY = "USD"
- TAX_RATE = 0.21
- COUPON_DISCOUNTS - словарь скидок

## Тесты
```bash
python -m pytest test_order_processing.py -v
