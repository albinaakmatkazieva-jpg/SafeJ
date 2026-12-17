"""Security smoke tests for the AI API. Start the server first: uvicorn main:app --port 8000

Usage: python tests/security_api_test.py [--url http://localhost:8000]
"""
import argparse
import time

import requests

CASES = [
    # (name, payload, expected status)
    ("валидный запрос", {"business_type": "cafe", "budget_max": 80000}, 200),
    ("нет обязательного поля", {"budget_max": 80000}, 422),
    ("неизвестный тип бизнеса", {"business_type": "spaceship", "budget_max": 80000}, 422),
    ("отрицательный бюджет", {"business_type": "cafe", "budget_max": -1}, 422),
    ("бюджет = 0", {"business_type": "cafe", "budget_max": 0}, 422),
    ("огромный бюджет", {"business_type": "cafe", "budget_max": 1e30}, 422),
    ("строка вместо числа", {"business_type": "cafe", "budget_max": "много"}, 422),
    ("area_min > area_max", {"business_type": "cafe", "budget_max": 80000, "area_min": 100, "area_max": 10}, 422),
    ("limit слишком большой", {"business_type": "cafe", "budget_max": 80000, "limit": 100000}, 422),
    ("SQL-инъекция в районе", {"business_type": "cafe", "budget_max": 80000, "districts": ["' OR '1'='1"]}, 200),
    ("SQL-инъекция в типе", {"business_type": "cafe'; DROP TABLE properties;--", "budget_max": 80000}, 422),
    ("XSS в районе", {"business_type": "cafe", "budget_max": 80000, "districts": ["<script>alert(1)</script>"]}, 200),
    ("неизвестный параметр", {"business_type": "cafe", "budget_max": 80000, "required_features": ["hack"]}, 422),
    ("слишком много районов", {"business_type": "cafe", "budget_max": 80000, "districts": ["a"] * 1000}, 422),
    ("очень длинная строка", {"business_type": "cafe", "budget_max": 80000, "districts": ["a" * 100000]}, 422),
    ("пустое тело", None, 422),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    base = ap.parse_args().url.rstrip("/")

    passed = 0
    for name, payload, expected in CASES:
        r = requests.post(f"{base}/match", json=payload, timeout=30)
        leak = "Traceback" in r.text or "File \"" in r.text
        reflected = payload and "<script>" in str(payload) and "<script>" in r.text
        ok = r.status_code == expected and not leak and not reflected
        passed += ok
        note = " (утечка трассировки!)" if leak else (" (отражён XSS!)" if reflected else "")
        print(f"{'OK  ' if ok else 'FAIL'} {name}: ожидали {expected}, получили {r.status_code}{note}")

    t0 = time.time()
    codes = [requests.post(f"{base}/match", json=CASES[0][1], timeout=30).status_code for _ in range(100)]
    dt = time.time() - t0
    print(f"\n100 запросов подряд: {dt:.1f} c, среднее {dt * 10:.0f} мс, ошибок: {sum(c != 200 for c in codes)}")
    print(f"Итого: {passed}/{len(CASES)} проверок пройдено")


if __name__ == "__main__":
    main()
