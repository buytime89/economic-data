
import os
import json
import math
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote

API_KEY = os.environ.get("ECOS_API_KEY")

if not API_KEY:
    raise SystemExit("ECOS_API_KEY is missing.")

now = datetime.now(timezone(timedelta(hours=9)))
end_date = now.strftime("%Y%m")

url = (
    "https://ecos.bok.or.kr/api/StatisticSearch/"
    + quote(API_KEY, safe="")
    + "/json/kr/1/1000/"
    + f"722Y001/M/200001/{end_date}/0101000"
)

try:
    with urlopen(url, timeout=30) as response:
        result = json.loads(response.read())
except Exception:
    raise SystemExit("ECOS API request failed.")

data = result.get("StatisticSearch", {})
rows = data.get("row", [])

if not rows:
    raise SystemExit("No economic data returned.")

records = []

for row in rows:
    try:
        value = float(row["DATA_VALUE"])
        if not math.isfinite(value):
            continue

        date = row["TIME"]

        records.append({
            "date": date[:4] + "-" + date[4:6],
            "value": value
        })
    except (ValueError, KeyError, TypeError):
        continue

records.sort(key=lambda x: x["date"])

if not records:
    raise SystemExit("No valid data found.")

output = {
    "name": "한국은행 기준금리",
    "source": "한국은행 경제통계시스템(ECOS)",
    "stat_code": "722Y001",
    "item_code": "0101000",
    "unit": "%",
    "frequency": "monthly",
    "updated_at": now.isoformat(),
    "latest": records[-1],
    "data": records
}

Path("data").mkdir(exist_ok=True)

Path("data/kr_base_rate.json").write_text(
    json.dumps(output, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Bank of Korea base rate saved.")
print("Records:", len(records))
print("Latest:", records[-1])
