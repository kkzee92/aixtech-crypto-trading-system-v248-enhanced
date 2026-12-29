"""Enhanced adaptive multi-factor BTC trend strategy (v248)."""

from typing import Any, Dict
from .base import BaseStrategy


class BTCTrendStrategy(BaseStrategy):
    """Adaptive multi-horizon trend + momentum + regime + ADX strategy for Bitcoin with dynamic weighted confluence."""

    def generate_signal(self, market_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        close = market_snapshot.get("close", 0)
        ema20 = market_snapshot.get("ema20", close)
        ema50 = market_snapshot.get("ema50", close)
        ema200 = market_snapshot.get("ema200", close)
        rsi = market_snapshot.get("rsi", 50)
        stoch_rsi = market_snapshot.get("stoch_rsi", 0.5)
        macd_hist = market_snapshot.get("macd_hist", 0)
        atr = market_snapshot.get("atr", close * 0.02)
        bb_deviation = market_snapshot.get("bb_deviation", 0.0)
        volume_ratio = market_snapshot.get("volume_ratio", 1.0)
        obv_trend = market_snapshot.get("obv_trend", 1.0)
        vwap = market_snapshot.get("vwap", close)
        supertrend_bullish = market_snapshot.get("supertrend_bullish", False)
        adx = market_snapshot.get("adx", 20.0)
        anomaly_score = market_snapshot.get("anomaly_score", 0.0)
        regime = market_snapshot.get("regime", "unknown")

        atr_pct = atr / close if close else 0.02
        # Adaptive anomaly threshold slightly looser in high vol
        anomaly_threshold = 0.62 + min(0.1, atr_pct * 2)

        # Anomaly veto
        if anomaly_score > anomaly_threshold:
            return {
                "action": "hold",
                "confidence": 0.94,
                "size_hint": 0.0,
                "rationale": "High anomaly score detected — standing aside (adaptive threshold)",
                "metadata": {"asset_class": "BTC", "style": "multi-factor-v248", "anomaly": True, "confluence_score": 0.0, "adx": adx},
            }

        # Multi-horizon trend alignment + Supertrend + ADX strength
        bullish_align = close > ema20 > ema50 > ema200 and supertrend_bullish and adx > 22
        bearish_align = close < ema20 < ema50 < ema200 and not supertrend_bullish and adx > 22

        # Momentum (RSI + StochRSI + MACD) and volume/OBV/VWAP/BB confirmation
        momentum_ok = (45 < rsi < 75 and stoch_rsi > 0.35 and macd_hist > 0) if bullish_align else (25 < rsi < 55 and stoch_rsi < 0.65 and macd_hist < 0)
        volume_ok = volume_ratio > 0.85 and obv_trend > 0.95
        vwap_ok = (close > vwap) if bullish_align else (close < vwap)
        bb_ok = (bb_deviation > -0.8) if bullish_align else (bb_deviation < 0.8)

        # Dynamic weighted confluence score (v248) — boost align/momentum in high ADX
        base_weights = {"align": 0.22, "momentum": 0.18, "volume": 0.14, "vwap": 0.14, "bb": 0.10, "regime": 0.12, "adx": 0.10}
        adx_boost = min(0.05, (adx - 20) / 100) if adx > 20 else 0
        weights = {k: v + (adx_boost if k in ("align", "momentum", "adx") else 0) for k, v in base_weights.items()}
        # Normalize roughly
        total_w = sum(weights.values())
        weights = {k: v / total_w for k, v in weights.items()}

        confirmations = {
            "align": 1.0 if (bullish_align or bearish_align) else 0.0,
            "momentum": 1.0 if momentum_ok else 0.0,
            "volume": min(1.0, max(0.0, (volume_ratio - 0.7) / 0.6) * (obv_trend / 1.1)),
            "vwap": 1.0 if vwap_ok else 0.0,
            "bb": 1.0 if bb_ok else 0.0,
            "regime": 1.0 if regime == "trending" else 0.25,
            "adx": min(1.0, adx / 40),
        }
        confluence_score = sum(weights[k] * confirmations[k] for k in weights)

        min_confluence = 0.60 if atr_pct < 0.03 else 0.66  # adaptive

        if regime == "trending" and bullish_align and momentum_ok and volume_ok and vwap_ok and confluence_score > min_confluence:
            action = "buy"
            confidence = min(0.93, 0.48 + confluence_score * 0.42 + (volume_ratio - 1) * 0.03)
            size_hint = min(0.024, 0.009 + (atr / close) * 0.28 * confluence_score * (adx / 30))
            rationale = "Adaptive multi-horizon EMA + Supertrend + ADX + dynamic weighted MACD/StochRSI/RSI momentum + volume/OBV/VWAP/BB in trending regime"
        elif regime == "trending" and bearish_align and momentum_ok and volume_ok and vwap_ok and confluence_score > min_confluence:
            action = "sell"
            confidence = min(0.88, 0.46 + confluence_score * 0.36)
            size_hint = min(0.024, 0.009 + (atr / close) * 0.28 * confluence_score * (adx / 30))
            rationale = "Adaptive multi-horizon EMA + Supertrend + ADX + dynamic weighted momentum + volume/OBV/VWAP/BB in trending regime"
        else:
            action = "hold"
            confidence = 0.18
            size_hint = 0.0
            rationale = f"No clear adaptive multi-factor alignment (regime={regime}, RSI={rsi:.1f}, ADX={adx:.1f}, confluence={confluence_score:.2f})"

        return {
            "action": action,
            "confidence": round(confidence, 3),
            "size_hint": round(size_hint, 4),
            "rationale": rationale,
            "metadata": {
                "asset_class": "BTC",
                "style": "adaptive-multi-factor-trend-v248",
                "regime": regime,
                "anomaly_score": anomaly_score,
                "confluence_score": round(confluence_score, 3),
                "atr_pct": round(atr_pct, 4),
                "adx": round(adx, 1),
                "indicators": {
                    "ema_align": bullish_align or bearish_align,
                    "supertrend": supertrend_bullish,
                    "rsi": rsi,
                    "stoch_rsi": stoch_rsi,
                    "macd_hist": macd_hist,
                    "volume_ratio": volume_ratio,
                    "obv_trend": obv_trend,
                    "vwap_dev": (close - vwap) / close if close else 0,
                    "bb_deviation": bb_deviation,
                },
            },
        }
