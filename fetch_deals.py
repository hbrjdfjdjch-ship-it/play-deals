"""يسحب عروض PS4/PS5 (متجر ألمانيا) من PlatPrices ويكتبها بملف deals.json.
التشغيل:  PLATPRICES_KEY=مفتاحك python3 fetch_deals.py
لا تحط المفتاح بملفات الموقع أبداً."""
import datetime, json, os, sys, urllib.request

URL = ("https://platprices.com/api/v2/deals?region=DE&hours=168"
       "&min_discount=20&sort=discount&order=desc&limit=40")

def convert(items):
    out = []
    for g in items:
        if g.get("IsDLC") or g.get("IsDemoOrSoundtrack"):
            continue
        base, sale = g.get("BasePrice"), g.get("SalePrice")
        if not base or sale is None or g.get("PriceCurrency") != "EUR":
            continue
        url = g.get("PSStoreURL") or ""
        out.append({
            "id": g["PPID"], "name": g["ProductName"],
            "platform": "PS5" if g.get("IsPS5") else "PS4",
            "base": base / 100, "sale": sale / 100,   # السعر بالسنت
            "url": url if url.startswith("https://") else "",
        })
    return out

def main():
    key = os.environ.get("PLATPRICES_KEY")
    if not key:
        sys.exit("ناقص المفتاح: PLATPRICES_KEY")
    req = urllib.request.Request(URL, headers={"X-API-Key": key, "User-Agent": "play-deals"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if not body.get("success"):
        sys.exit(f"خطأ من PlatPrices: {body.get('error')}")
    games = convert(body["data"])
    if not games:
        sys.exit("ما رجعت عروض، ما غيّرت الملف.")
    with open("deals.json", "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.date.today().isoformat(), "games": games}, f, ensure_ascii=False)
    print(f"تم: {len(games)} عرض")

if __name__ == "__main__":
    main()
