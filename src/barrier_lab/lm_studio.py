"""Zero-dependency local LM Studio Exotic Barrier Pin-Risk & Hedging Desk Brief."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import BarrierOptionSpec, BarrierPriceResult


@dataclass(frozen=True)
class BarrierDeskMemo:
    """Structured Exotic Barrier Options Desk memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(spec: BarrierOptionSpec, res: BarrierPriceResult) -> str:
    dist_pct = (spec.spot - spec.barrier) / max(1e-6, spec.spot) * 100.0
    pin_flag = "HIGH BARRIER PIN / GAP RISK — OVERHEDGE BARRIER BY 1-2%" if dist_pct < 10.0 else "MODERATE BARRIER DISTANCE"
    disc_pct = (1.0 - res.closed_form_price / max(1e-6, res.vanilla_price)) * 100.0
    return (
        f"Exotic Barrier Options Desk Memo (Deterministic Offline Fallback) — {pin_flag}\n"
        f"- Valuation & Parity: {spec.barrier_type} Closed-Form=${res.closed_form_price:.4f} vs Bridge-MC=${res.mc_bridge_price:.4f} "
        f"(±{res.mc_std_error:.4f}); Vanilla=${res.vanilla_price:.4f} ({disc_pct:.1f}% knock-out discount), Parity Knock-In=${res.knock_in_parity_price:.4f}.\n"
        f"- Barrier Distance: Spot={spec.spot:.2f} vs Barrier={spec.barrier:.2f} ({dist_pct:.1f}% cushion), "
        f"Continuous Knock-Out Prob={res.knock_out_prob*100:.1f}%.\n"
        f"- Hedging Note: Delta & Gamma jump discontinuously near H={spec.barrier:.2f}; use static call-spread / barrier shift overhedging.\n"
        f"- Model Risk: Brownian-bridge correction eliminates discrete-monitoring overpricing bias in Monte Carlo."
    )


def generate_barrier_desk_memo(
    spec: BarrierOptionSpec,
    res: BarrierPriceResult,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> BarrierDeskMemo:
    """Call local LM Studio OpenAI-compatible API for an exotic barrier hedging brief."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are an Exotic Equity Derivatives Trader reviewing a continuous barrier option. "
        "Provide a concise 4-bullet pricing, pin-risk, and hedging memo:\n"
        f"Type={spec.barrier_type}, S={spec.spot}, K={spec.strike}, H={spec.barrier}, T={spec.maturity}Y, Vol={spec.vol:.1%}\n"
        f"ClosedForm=${res.closed_form_price:.4f}, BridgeMC=${res.mc_bridge_price:.4f}, Vanilla=${res.vanilla_price:.4f}, P(KO)={res.knock_out_prob:.1%}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior Exotic Derivatives Quant & Barrier Trader."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return BarrierDeskMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return BarrierDeskMemo(source="offline_fallback", model="deterministic-exotics", memo=_offline_fallback(spec, res))
