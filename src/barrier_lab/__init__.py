"""Closed-Form Reiner-Rubinstein & Brownian-Bridge Monte Carlo Barrier Option Pricer."""

from .engine import (
    BarrierOptionSpec,
    BarrierPriceResult,
    bsm_vanilla_call,
    price_barrier_closed_form,
    price_barrier_mc_bridge,
)
from .report import generate_html_report

__all__ = [
    "BarrierOptionSpec",
    "BarrierPriceResult",
    "bsm_vanilla_call",
    "price_barrier_closed_form",
    "price_barrier_mc_bridge",
    "generate_html_report",
]
