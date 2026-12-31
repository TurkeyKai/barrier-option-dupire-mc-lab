"""Closed-Form Reiner-Rubinstein & Brownian-Bridge Monte Carlo Barrier Option Pricer."""

from .engine import (
    BarrierOptionSpec,
    BarrierPriceResult,
    bsm_vanilla_call,
    price_barrier_closed_form,
    price_barrier_mc_bridge,
)
from .lm_studio import BarrierDeskMemo, generate_barrier_desk_memo
from .report import generate_html_report

__all__ = [
    "BarrierOptionSpec",
    "BarrierPriceResult",
    "bsm_vanilla_call",
    "price_barrier_closed_form",
    "price_barrier_mc_bridge",
    "BarrierDeskMemo",
    "generate_barrier_desk_memo",
    "generate_html_report",
]
