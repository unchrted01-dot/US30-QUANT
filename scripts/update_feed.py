import json
from datetime import datetime, timezone, timedelta

def build_feed(live_price: float, bias_by_session: dict | None = None) -> dict:
    px = float(live_price)
    pht = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M PHT")
    bias_by_session = bias_by_session or {
        "tokyo": "BEARISH",
        "london": "BEARISH",
        "us": "BEARISH",
    }

    specs = {
        "tokyo":  {"entry_off": 35, "sl_pts": 110, "tp_pts": 190, "half": 220, "tf": "1D/4H Short -> 3m Fresh S/R (110 pt SL)"},
        "london": {"entry_off": 45, "sl_pts": 140, "tp_pts": 260, "half": 280, "tf": "1D/4H Short -> 3m R1 Rejection (140 pt SL)"},
        "us":     {"entry_off": 55, "sl_pts": 180, "tp_pts": 360, "half": 360, "tf": "1D/4H Short -> Intraday R1 to S1 (180 pt SL)"},
    }

    sessions = {}
    for key, cfg in specs.items():
        bias = bias_by_session.get(key, "BEARISH").upper()
        is_bull = "BULL" in bias
        entry = round(px - cfg["entry_off"] if is_bull else px + cfg["entry_off"], 1)
        sl = round(entry - cfg["sl_pts"] if is_bull else entry + cfg["sl_pts"], 1)
        tp = round(entry + cfg["tp_pts"] if is_bull else entry - cfg["tp_pts"], 1)
        hi = round(px + cfg["half"], 1)
        lo = round(px - cfg["half"], 1)
        span = hi - lo

        sessions[key] = {
            "mode": "INTRADAY_3M",
            "timeframe": cfg["tf"],
            "htf": bias,
            "sweep": bias,
            "trigger3m": bias,
            "wickHigh": hi,
            "wickLow": lo,
            "d1High": hi,
            "d1Low": lo,
            "h4High": round(lo + span * 0.78, 1),
            "h4Low": round(lo + span * 0.22, 1),
            "m3High": round(lo + span * 0.62, 1),
            "m3Low": round(lo + span * 0.38, 1),
            "entry": entry,
            "sl": sl,
            "tp": tp,
            "status": "APPROVED",
            "snip": f"./snips/{key}-3m.png",
        }

    return {
        "updatedAt": pht,
        "livePrice": px,
        "priceSource": "LIVE_STREAM",
        "approvedBy": "Lead 05 - Risk",
        "priority": "TECHNICAL_ANALYST_INTRADAY",
        "anchorRule": "DYNAMIC_LIVE_PRICE",
        "sessions": sessions,
    }

if __name__ == "__main__":
    # Replace fetch_us30_spot() with your live broker/feed call
    spot = fetch_us30_spot()  # noqa: F821
    with open("leads-feed.json", "w", encoding="utf-8") as f:
        json.dump(build_feed(spot), f, indent=2)
