"""
4H-Kerzen des Benchmarks (QQQ) ab 2016 über Alpaca — Grundlage für Studien zur
Marktampel (Struktur des NASDAQ-100 auf 4H), gebaut exakt wie die 4H-Kerzen der
Aktien (fetch_alpaca_4h.yahoo_like_hourly → rs_core.hourly_to_4h_rows).

Ausgabe: data/backtest_history/charts/_benchmark_4h.json
         {"ticker": "QQQ", "h4": [[datum zeit, o, h, l, c], ...]}

Zugang: Secrets ALPACA_API_KEY / ALPACA_API_SECRET. Aufruf:
python3 backtest_history/fetch_benchmark_4h.py [SYMBOL]
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
sys.path.insert(0, _HERE)

from rs_core import hourly_to_4h_rows                      # noqa: E402
from alpaca import choose_feed, credentials, fetch_bars     # noqa: E402
from fetch_alpaca_4h import FETCH_START, yahoo_like_hourly  # noqa: E402

OUT = os.path.join(os.path.dirname(_HERE), "data", "backtest_history", "charts", "_benchmark_4h.json")


def main():
    symbol = sys.argv[1] if len(sys.argv) > 1 else "QQQ"
    key, secret = credentials()
    if not key:
        raise SystemExit("ALPACA_API_KEY / ALPACA_API_SECRET fehlen.")
    feed = choose_feed(symbol, key, secret)
    end = (datetime.now(timezone.utc) - timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")
    bars = fetch_bars([symbol], f"{FETCH_START}T00:00:00Z", end, feed, key, secret).get(symbol) or []
    rows = hourly_to_4h_rows(yahoo_like_hourly(bars), decimals=4) if bars else []
    if not rows:
        raise SystemExit(f"Keine Kerzen für {symbol}.")
    payload = {"ticker": symbol, "feed": feed,
               "h4": [[r["d"], r["o"], r["h"], r["l"], r["c"]] for r in rows]}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    print(f"{symbol}: {len(rows)} 4H-Kerzen {rows[0]['d']} … {rows[-1]['d']} (Feed {feed}) → {OUT}")


if __name__ == "__main__":
    main()
