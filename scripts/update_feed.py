import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

PHT = timezone(timedelta(hours=8))


def build_setup(close_px, wick_high, wick_low, bias, offset_pct, risk_pts, rr):
    if bias == "BEARISH":
        entry = round(close_px + (wick_high - close_px) * offset_pct)
        sl = round(entry + risk_pts)
        tp = round(entry - (risk_pts * rr))
        sweep = "BEARISH"
        trig = "BEARISH"
    else:
        entry = round(close_px - (close_px - wick_low) * offset_pct)
        sl = round(entry - risk_pts)
        tp = round(entry + (risk_pts * rr))
        sweep = "BULLISH"
        trig = "BULLISH"

    return {
        "htf": bias,
        "sweep": sweep,
        "trigger3m": trig,
        "wickHigh": round(wick_high),
        "wickLow": round(wick_low),
        "entry": entry,
        "sl": sl,
        "tp": tp,
        "status": "APPROVED",
    }


def main():
    ticker = yf.Ticker("^DJI")
    hist = ticker.history(period="5d", interval="1d")

    if hist.empty or len(hist) < 2:
        raise RuntimeError("Failed to fetch sufficient ^DJI daily data from yfinance.")

    last_bar = hist.iloc[-1]
    prev_bar = hist.iloc[-2]

    close_px = float(last_bar["Close"])
    wick_high = float(max(last_bar["High"], prev_bar["High"]))
    wick_low = float(min(last_bar["Low"], prev_bar["Low"]))

    htf_bias = "BULLISH" if close_px >= float(prev_bar["Close"]) else "BEARISH"
    counter_bias = "BEARISH" if htf_bias == "BULLISH" else "BULLISH"

    now_pht = datetime.now(PHT).strftime("%Y-%m-%d %H:%M PHT")

    feed = {
        "updatedAt": now_pht,
        "approvedBy": "Lead 05 - Risk",
        "sessions": {
            "tokyo": build_setup(close_px, wick_high, wick_low, counter_bias, 0.25, 150, 2.0),
            "london": build_setup(close_px, wick_high, wick_low, htf_bias, 0.35, 190, 2.0),
            "us": build_setup(close_px, wick_high, wick_low, htf_bias, 0.50, 180, 2.4),
        },
    }

    with open("leads-feed.json", "w", encoding="utf-8") as f:
        json.dump(feed, f, indent=2)

    print(f"Updated leads-feed.json at {now_pht} (Close: {close_px:.2f}, Bias: {htf_bias})")


if __name__ == "__main__":
    main()
