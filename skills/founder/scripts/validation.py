"""One source for the published schema and dependency-free runtime checks."""
import json
from decimal import Decimal
from language import tr

TEXT = {"type": "string", "pattern": r"\S", "maxLength": 160}
AMOUNT = {"type": "number", "minimum": 0, "maximum": 1e15}
PERCENT = {"type": "number", "minimum": 0, "exclusiveMaximum": 100}
COSTS = {"type": "array", "items": {
    "type": "object", "required": ["label", "cost"], "additionalProperties": False,
    "properties": {"label": TEXT, "cost": AMOUNT}}}
MONTHS = {"type": "array", "items": AMOUNT, "minItems": 12, "maxItems": 12}
MODELS = ["product", "saas", "agency", "marketplace"]
PROPS = {
    "model": {"type": "string", "enum": MODELS},
    "project": TEXT, "unit": TEXT, "currency": TEXT,
    "price": {**AMOUNT, "exclusiveMinimum": 0},
    "days_per_month": {"type": "integer", "minimum": 1, "maximum": 31},
    "plan_per_day": AMOUNT, "budget": AMOUNT, "capacity_per_day": AMOUNT,
    "variable": COSTS, "fixed_monthly": COSTS, "startup": COSTS,
    "ramp_per_day": MONTHS, "cash_locked": MONTHS, "cash_released": MONTHS,
    "prepaid_cost_per_unit": AMOUNT, "opening_inventory": AMOUNT, "cac": AMOUNT, "return_cost": AMOUNT,
    "initial_customers": AMOUNT,
    "conversion_pct": {"type": "number", "exclusiveMinimum": 0, "maximum": 100},
    **{key: PERCENT for key in ("fee_pct", "acquiring_pct", "turnover_tax_pct",
        "profit_tax_pct", "churn_pct", "return_pct", "defect_pct")},
}
SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object", "additionalProperties": False, "properties": PROPS,
    "required": "project unit currency price days_per_month plan_per_day fee_pct variable fixed_monthly startup".split(),
    "if": {"required": ["model"], "properties": {"model": {"const": "saas"}}},
    "then": {"required": ["churn_pct", "cac"]},
    "else": {"not": {"anyOf": [{"required": [k]} for k in ("initial_customers", "churn_pct")]}}
}


def check(value, rule, path="numbers"):
    def fail(en, ru):
        raise ValueError(f"{path} — " + tr(en, ru))
    kind = rule["type"]
    if kind == "object":
        if not isinstance(value, dict):
            fail("expected an object", "нужен объект")
        required = list(rule["required"])
        if path == "numbers" and value.get("model") == "saas":
            required += SCHEMA["then"]["required"]
        missing = [k for k in required if k not in value]
        if missing:
            raise ValueError(path + tr(" missing fields — ", " нужны поля — ") + ", ".join(missing))
        for key, v in value.items():
            if key not in rule["properties"]:
                raise ValueError(tr("Unknown field ", "Неизвестное поле ") + path + "." + key)
            check(v, rule["properties"][key], path + "." + key)
        if path == "numbers" and value.get("model") != "saas" and {"churn_pct", "initial_customers"} & value.keys():
            fail("churn_pct and initial_customers require model=saas", "churn_pct и initial_customers применимы только к model=saas")
    elif kind == "string":
        if not isinstance(value, str) or not value.strip() or len(value) > 160:
            fail("enter nonempty text up to 160 characters", "нужен текст длиной от 1 до 160 знаков")
        if "enum" in rule and value not in rule["enum"]:
            fail("choose " + ", ".join(MODELS), "выберите " + ", ".join(MODELS))
    elif kind == "array":
        if not isinstance(value, list):
            fail("expected an array", "нужен список")
        if "minItems" in rule and len(value) != 12:
            fail("expected 12 monthly values", "нужны 12 значений по месяцам")
        for i, item in enumerate(value):
            check(item, rule["items"], f"{path}[{i}]")
    else:
        if isinstance(value, bool) or not isinstance(value, (float, int, Decimal)) or not Decimal(str(value)).is_finite():
            fail("expected a finite number", "нужно конечное число")
        if kind == "integer" and value != int(value):
            fail("expected a whole number", "нужно целое число")
        for op, symbol, bad in [("exclusiveMinimum", ">", lambda x: value <= x),
                                ("minimum", "≥", lambda x: value < x),
                                ("exclusiveMaximum", "<", lambda x: value >= x),
                                ("maximum", "≤", lambda x: value > x)]:
            if op in rule and bad(rule[op]):
                limit = f" {symbol} {rule[op]:g}"
                fail("expected a value" + limit, "нужно значение" + limit)
    return value


def validate(data):
    return check(data, SCHEMA)


def read_numbers(path):
    try:
        return validate(json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal))
    except json.JSONDecodeError as error:
        raise ValueError(tr("Invalid JSON, line ", "Ошибка JSON в строке ") + str(error.lineno)) from error


if __name__ == "__main__":
    print(json.dumps(SCHEMA, indent=2))
