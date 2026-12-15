"""Helpers shared by the listing scrapers."""
import re


def property_type(obj_type: str, title: str = "") -> str:
    t = f"{obj_type} {title}".lower()
    rules = [
        ("salon", ["салон", "красот", "парикмах", "барбер", "spa", "спа", "космет", "массаж", "маникюр"]),
        ("cafe", ["кафе", "ресторан", "общепит", "кофейн", "бар", "столов", "фастфуд"]),
        ("warehouse", ["склад", "цех", "производ", "ангар", "завод"]),
        ("office", ["офис", "кабинет", "бизнес-центр", "бизнес центр", "коворкинг"]),
        ("shop", ["магазин", "торгов", "бутик", "павильон", "киоск", "шоурум"]),
        ("medical", ["медицин", "стоматолог", "клиник"]),
    ]
    for cat, words in rules:
        if any(w in t for w in words):
            return cat
    return "other"


AREA_RE = re.compile(r"(\d{1,5}(?:[.,]\d{1,2})?)\s*(?:м2|м²|м\.кв|кв\.?\s*м|кв\.?м|квадрат|кв\b|m2)",
                     re.IGNORECASE)


def area_from_text(text: str):
    m = AREA_RE.search(str(text))
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    return v if 5 <= v <= 20000 else None
