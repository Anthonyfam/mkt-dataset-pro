#!/usr/bin/env python3
from pathlib import Path
import pandas as pd

U = Path("data/underlyings")
D = Path("data/derived"); D.mkdir(parents=True, exist_ok=True)
MAG7 = ["AAPL","MSFT","AMZN","NVDA","GOOGL","META","TSLA"]

def load_one(tkr: str) -> pd.DataFrame:
    f = U / f"{tkr}_daily.csv"
    df = pd.read_csv(f)

    # --- find a date column even if header is odd/unnamed ---
    date_col = "Date" if "Date" in df.columns else df.columns[0]

    # remove accidental repeated header rows
    df = df[df[date_col] != "Date"]

    # ensure datetime for dates
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # find a Close column case-insensitively
    close_col = next((c for c in df.columns if c.lower() == "close"), None)
    if close_col is None:
        raise ValueError(f"{tkr}: no 'Close' column in {f}")

    # coerce numeric
    df[close_col] = pd.to_numeric(df[close_col], errors="coerce")

    # keep standard OHLCV if they exist
    keep = [c for c in ["Open","High","Low","Close","Adj Close","Volume"] if c in df.columns]
    core = ["Date"] + keep
    # rename columns to standard names
    df = df.rename(columns={date_col: "Date"})
    if close_col != "Close":
        df = df.rename(columns={close_col: "Close"})

    # drop bad rows, dedupe by Date, sort
    df = df.dropna(subset=["Date","Close"]).sort_values("Date").drop_duplicates(subset=["Date"], keep="last")

    # Select only available columns (Date always first)
    df = df[["Date"] + [c for c in keep if c in df.columns]].copy()
    df["Ticker"] = tkr
    return df

def main():
    frames = [load_one(t) for t in MAG7]
    long = (pd.concat(frames, ignore_index=True)
              .sort_values(["Date","Ticker"])
              .drop_duplicates(subset=["Date","Ticker"], keep="last"))
    long.to_csv(D/"MAG7_long.csv", index=False)

    wide_close = (long.pivot(index="Date", columns="Ticker", values="Close")
                       .sort_index())
    wide_close.to_csv(D/"MAG7_wide_close.csv")

    # Equal-weighted index (base 100, requires all 7 to be present)
    ew = wide_close.dropna(how="any")
    if not ew.empty:
        ew_idx = (ew.pct_change().add(1)).cumprod() * 100.0
        ew_idx.to_csv(D/"MAG7_equal_weight_index.csv")
    else:
        pd.DataFrame(columns=["MAG7_EQW_INDEX"]).to_csv(D/"MAG7_equal_weight_index.csv", index=False)

    print("[OK] Wrote MAG7_long.csv, MAG7_wide_close.csv, MAG7_equal_weight_index.csv")

if __name__ == "__main__":
    main()
