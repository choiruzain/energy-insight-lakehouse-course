# Databricks notebook source
from pathlib import Path
import re
from urllib.request import Request, urlopen

dbutils.widgets.text("months", "202506")
months = {m.strip() for m in dbutils.widgets.get("months").split(",")}
base = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"
folder = Path("/Volumes/workspace/tf_lab/landing/aemo")
folder.mkdir(exist_ok=True)
files = []

for month in sorted(months):
    if not re.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])", month):
        raise ValueError("Enter comma-separated months in YYYYMM format")
    for region in ("NSW1", "QLD1", "VIC1", "SA1", "TAS1"):
        name = f"PRICE_AND_DEMAND_{month}_{region}.csv"
        path = folder / name
        files.append(path)
        if path.is_file() and path.stat().st_size:
            continue
        request = Request(base + name, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=60) as response:
            data = response.read()
        assert len(data) > 1024, name
        path.write_bytes(data)

for path in files:
    assert path.is_file() and path.stat().st_size > 1024, path
print(f"{len(files)} files ready")
