#!/usr/bin/env python3
from pathlib import Path
import yfinance as yf
import pandas as pd
from time import sleep

OUT = Path("data/underlyings"); OUT.mkdir(parents=True, exist_ok=True)

def ok(msg): print("[OK]", msg)
def warn(msg): print("[WARN]", msg)

def write_clean(df: pd.DataFrame, out_path: Path):
    df = df.dropna(how="all")
    df.index = pd.to_datetime(df.index, errors="coerce")
    df.index.name = "Date"
    df = df[~df.index.duplicated(keep="last")]
    out_path.write_text(df.to_csv())

def dl_daily(tkr: str, start: str, out_name: str, tries:int=3):
    for i in range(tries):
        df = yf.download(tkr, start=start, interval="1d",
                         auto_adjust=False, progress=False, threads=False)
        if not df.empty: break
        warn(f"{tkr}: empty on try {i+1}/{tries}, retrying…"); sleep(1.2)
    if df.empty:
        warn(f"{tkr}: no data after retries"); return
    write_clean(df, OUT/out_name)
    print(f"[OK] {tkr} -> {out_name} rows={len(df)} first={df.index.min().date()} last={df.index.max().date()}")

def main():
    # Index proxies (daily back to earliest)
    dl_daily("^GSPC","1950-01-01","SPX_index_daily.csv")   # proxy for SPY pre-1993
    dl_daily("^DJI" ,"1950-01-01","DJI_index_daily.csv")   # Dow back to 1950
    dl_daily("^RUT" ,"1984-01-01","RUT_index_daily.csv")   # Russell 2000 inception 1984
    dl_daily("GLD"  ,"2004-01-01","GLD_daily.csv")         # GLD inception 2004

    # MAG7 from IPO
    for tkr, start in [
        ("AAPL","1980-01-01"),
        ("MSFT","1986-01-01"),
        ("AMZN","1997-01-01"),
        ("NVDA","1999-01-01"),
        ("GOOGL","2004-01-01"),
        ("META","2012-01-01"),
        ("TSLA","2010-01-01"),
    ]:
        dl_daily(tkr, start, f"{tkr}_daily.csv")

if __name__ == "__main__":
    main()
