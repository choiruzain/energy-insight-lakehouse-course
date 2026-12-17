"""Download AEMO's monthly price and demand files. Usage: python scripts/download_data.py 202504 202505 202506"""
import sys
import urllib.request
from pathlib import Path

URL = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_{month}_{region}.csv"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def download(month: str, region: str = "VIC1") -> None:
    target = RAW / f"PRICE_AND_DEMAND_{month}_{region}.csv"
    request = urllib.request.Request(URL.format(month=month, region=region), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    if not data.startswith(b"REGION,SETTLEMENTDATE"):
        raise SystemExit(f"{target.name}: this is not the expected CSV file")
    target.write_bytes(data)
    print(f"{target.name}: {len(data) // 1024} KB")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for month in sys.argv[1:] or ["202504", "202505", "202506"]:
        download(month)
