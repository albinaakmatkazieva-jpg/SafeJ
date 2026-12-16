import re, glob, os
import pandas as pd

phone_re = re.compile(r"(?:\+?996|\b0)[\s\-()]*\d{3}[\s\-()]*\d{2,3}[\s\-]*\d{2,3}")
email_re = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
skip_cols = ("url", "photo", "id", "h3")   # ссылки и ID дают ложные срабатывания

total = 0
for path in sorted(glob.glob("data/processed/*.csv")):
    f = os.path.basename(path)
    d = pd.read_csv(path)
    if "title" in d.columns or "description" in d.columns:
        cols = [c for c in ("title", "description") if c in d.columns]
    else:
        cols = [c for c in d.columns
                if d[c].dtype == object and not any(s in c.lower() for s in skip_cols)]
    text = d[cols].fillna("").astype(str).agg(" | ".join, axis=1) if cols else pd.Series([], dtype=str)

    found = 0
    examples = []
    for t in text:
        for m in phone_re.finditer(t):
            found += 1
            if len(examples) < 5:
                s = max(m.start() - 40, 0)
                examples.append(t[s:m.end() + 20].replace("\n", " "))
    emails = int(text.apply(lambda t: bool(email_re.search(t))).sum()) if len(text) else 0
    total += found + emails

    mark = "OK " if found == 0 and emails == 0 else "!!!"
    print(f"{mark} {f}: {len(d)} строк | телефонов: {found} | e-mail: {emails}")
    for e in examples:
        print("      ...", e, "...")

print("\nИТОГО находок:", total)