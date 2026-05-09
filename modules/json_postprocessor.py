from decimal import Decimal, ROUND_DOWN, InvalidOperation

def safe_decimal(value):
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal('0')

def enrich_and_validate(json_data: dict, logs: list) -> dict:
    if "ADDITIONAL" not in json_data:
        json_data["ADDITIONAL"] = {}

    json_data["ADDITIONAL"].update({
        "department": "ЦУМ (ОСНОВНОЕ)",
    })

    calc = json_data.get("CALC", {})
    price_without_vat = safe_decimal(calc.get("price_without_vat"))
    all_vat = safe_decimal(calc.get("all_vat"))
    price_with_vat = safe_decimal(calc.get("price_with_vat"))

    expenses = json_data.get("EXPENSES_AND_OTHER_ASSETS", [])

    sum_amounts = Decimal('0')
    sum_vat = Decimal('0')

    for item in expenses:
        amount = safe_decimal(item.get("amount"))
        vat_rate = item.get("vat_rate")
        sum_amounts += amount
        if vat_rate == "20%":
            sum_vat += (amount * Decimal('0.20')).quantize(Decimal('0.01'), rounding=ROUND_DOWN)

    expected_with_vat = (sum_amounts + sum_vat).quantize(Decimal('0.01'), rounding=ROUND_DOWN)

    def adjust_amounts(diff: Decimal):
        for item in expenses:
            if item.get("vat_rate") == "20%":
                old_amount = safe_decimal(item.get("amount"))
                old_price = safe_decimal(item.get("price"))
                new_amount = old_amount + diff
                new_price = old_price + diff
                item["amount"] = float(new_amount)
                item["price"] = float(new_price)
                logs.append(f"⚙️ Коригування: до позиції №{item.get('number')} додано {diff} грн")
                break

    # Перевірка суми без ПДВ
    diff_amount = (price_without_vat - sum_amounts).quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    if abs(diff_amount) <= Decimal('0.01') and diff_amount != 0:
        adjust_amounts(diff_amount)
        sum_amounts += diff_amount
        sum_vat = Decimal('0')
        for item in expenses:
            amount = safe_decimal(item.get("amount"))
            vat_rate = item.get("vat_rate")
            if vat_rate == "20%":
                sum_vat += (amount * Decimal('0.20')).quantize(Decimal('0.01'), rounding=ROUND_DOWN)
        expected_with_vat = (sum_amounts + sum_vat).quantize(Decimal('0.01'), rounding=ROUND_DOWN)

        if diff_amount > 0:
            json_data["ADDITIONAL"]["comment"] = "Додав 1 копійку для вирівнювання"
        elif diff_amount < 0:
            json_data["ADDITIONAL"]["comment"] = "Прибрав 1 копійку для вирівнювання"

    diff_vat = (all_vat - sum_vat).quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    if abs(diff_vat) > Decimal('0.01'):
        json_data["ADDITIONAL"]["validation_error_vat"] = (
            f"❌ Сума ПДВ не збігається: CALC={all_vat} vs Рядки={sum_vat}"
        )

    diff_with_vat = (price_with_vat - expected_with_vat).quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    if abs(diff_with_vat) > Decimal('0.01'):
        json_data["ADDITIONAL"]["validation_error_total"] = (
            f"❌ Сума з ПДВ не збігається: CALC={price_with_vat} vs Рядки={expected_with_vat}"
        )

    logs.append(f"✅ Сума перевірено: рядки = {sum_amounts} + {sum_vat} = {expected_with_vat}")

    return json_data
