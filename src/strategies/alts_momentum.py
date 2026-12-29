"""Enhanced momentum strategy for major alts (v248)."""

from typing import Any, Dict
from .base import BaseStrategy


class AltsMomentumStrategy(BaseStrategy):
    """Liquidity-aware momentum with relative strength and OBV/ADX (v248)."""

    def generate_signal(self, market_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        rsi = market_snapshot.get("rsi", 50)
        volume_ratio = market_snapshot.get("volume_ratio", 1.0)
        obv_trend = market_snapshot.get("obv_trend", 1.0)
        relative = market_snapshot.get("relative_strength_btc", 1.0)
        adx = market_snapshot.get("adx", 20.0)
        anomaly_score = market_snapshot.get("anomaly_score", 0.0)
        liquidity = market_snapshot.get("liquidity_usd", 0)

        if anomaly_score > 0.65 or liquidity < 1_000_000:
            return {"action": "hold", "confidence": 0.92, "size_hint": 0.0, "rationale": "Anomaly or low liquidity", "metadata": {"asset_class": "Alts", "style": "v248"}}

        if rsi > 55 and volume_ratio > 1.1 and obv_trend > 1.02 and relative > 1.05 and adx > 23:
            action = "buy"
            confidence = 0.78
            size_hint = 0.012
            rationale = "Alt momentum with volume/OBV, relative strength, and ADX confirmation"
        else:
            action = "hold"
            confidence = 0.25
            size_hint = 0.0
            rationale = "Insufficient alt momentum alignment"

        return {
            "action": action,
            "confidence": confidence,
            "size_hint": size_hint,
            "rationale": rationale,
            "metadata": {"asset_class": "Alts", "style": "momentum-v248", "adx": adx, "obv_trend": obv_trend},
        }
