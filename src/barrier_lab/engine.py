"""Zero-dependency Reiner-Rubinstein Closed-Form & Brownian-Bridge MC Barrier Option Pricer."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class BarrierOptionSpec:
    spot: float = 100.0
    strike: float = 100.0
    barrier: float = 85.0
    maturity: float = 1.0
    rate: float = 0.04
    vol: float = 0.25
    barrier_type: str = "down_and_out_call"  # down_and_out_call, down_and_in_call


@dataclass(frozen=True)
class BarrierPriceResult:
    barrier_type: str
    closed_form_price: float
    vanilla_price: float
    knock_in_parity_price: float
    mc_bridge_price: float
    mc_std_error: float
    knock_out_prob: float


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bsm_vanilla_call(s: float, k: float, t: float, r: float, vol: float) -> float:
    sqrt_t = math.sqrt(t)
    d1 = (math.log(s / k) + (r + 0.5 * vol * vol) * t) / (vol * sqrt_t)
    d2 = d1 - vol * sqrt_t
    return s * _norm_cdf(d1) - k * math.exp(-r * t) * _norm_cdf(d2)


def price_barrier_closed_form(spec: BarrierOptionSpec) -> float:
    """Exact Reiner-Rubinstein (1991) closed-form continuous down-and-out / down-and-in call (H <= K)."""
    s, k, h, t, r, v = spec.spot, spec.strike, spec.barrier, spec.maturity, spec.rate, spec.vol
    if s <= 0.0 or k <= 0.0 or h <= 0.0 or t <= 0.0 or v <= 0.0:
        raise ValueError("spot, strike, barrier, maturity, and vol must be positive")
    if spec.barrier_type not in ("down_and_out_call", "down_and_in_call"):
        raise ValueError("barrier_type must be 'down_and_out_call' or 'down_and_in_call'")

    vanilla = bsm_vanilla_call(s, k, t, r, v)
    if s <= h:
        return 0.0 if spec.barrier_type == "down_and_out_call" else vanilla

    lam = (r + 0.5 * v * v) / (v * v)
    sqrt_t = math.sqrt(t)
    if h <= k:
        y = math.log((h * h) / (s * k)) / (v * sqrt_t) + lam * v * sqrt_t
        c_di = s * ((h / s) ** (2.0 * lam)) * _norm_cdf(y) - k * math.exp(-r * t) * ((h / s) ** (2.0 * lam - 2.0)) * _norm_cdf(y - v * sqrt_t)
        c_do = max(0.0, vanilla - c_di)
    else:
        x1 = math.log(s / h) / (v * sqrt_t) + lam * v * sqrt_t
        y1 = math.log(h / s) / (v * sqrt_t) + lam * v * sqrt_t
        c_do = (
            s * _norm_cdf(x1)
            - k * math.exp(-r * t) * _norm_cdf(x1 - v * sqrt_t)
            - s * ((h / s) ** (2.0 * lam)) * _norm_cdf(y1)
            + k * math.exp(-r * t) * ((h / s) ** (2.0 * lam - 2.0)) * _norm_cdf(y1 - v * sqrt_t)
        )
        c_do = max(0.0, c_do)
        c_di = max(0.0, vanilla - c_do)
    return c_do if spec.barrier_type == "down_and_out_call" else c_di


def price_barrier_mc_bridge(
    spec: BarrierOptionSpec,
    n_paths: int = 3000,
    n_steps: int = 60,
    seed: int = 42,
) -> BarrierPriceResult:
    """Monte Carlo barrier pricer with Brownian-bridge continuous-barrier hit adjustment."""
    closed = price_barrier_closed_form(spec)
    vanilla = bsm_vanilla_call(spec.spot, spec.strike, spec.maturity, spec.rate, spec.vol)
    dt = spec.maturity / n_steps
    sqrt_dt = math.sqrt(dt)
    drift = (spec.rate - 0.5 * spec.vol * spec.vol) * dt
    df = math.exp(-spec.rate * spec.maturity)
    log_h = math.log(spec.barrier)
    two_v2_dt = 2.0 * (spec.vol ** 2) * dt

    rng = random.Random(seed)
    payoffs = []
    ko_hits = 0

    for _ in range(n_paths):
        log_s = math.log(spec.spot)
        hit = log_s <= log_h
        for _ in range(n_steps):
            prev_log = log_s
            log_s += drift + spec.vol * sqrt_dt * rng.gauss(0.0, 1.0)
            if not hit:
                if log_s <= log_h:
                    hit = True
                else:
                    # Brownian-bridge intra-step barrier hitting probability
                    p_hit = math.exp(-2.0 * (prev_log - log_h) * (log_s - log_h) / max(two_v2_dt, 1e-12))
                    if rng.random() < p_hit:
                        hit = True
        if hit:
            ko_hits += 1
        s_t = math.exp(log_s)
        intr = max(0.0, s_t - spec.strike)
        if spec.barrier_type == "down_and_out_call":
            pay = 0.0 if hit else df * intr
        else:
            pay = df * intr if hit else 0.0
        payoffs.append(pay)

    mean_p = sum(payoffs) / n_paths
    var_p = sum((x - mean_p) ** 2 for x in payoffs) / max(1, n_paths - 1)
    se = math.sqrt(var_p / n_paths)
    parity = vanilla - closed
    return BarrierPriceResult(
        barrier_type=spec.barrier_type,
        closed_form_price=closed,
        vanilla_price=vanilla,
        knock_in_parity_price=parity,
        mc_bridge_price=mean_p,
        mc_std_error=se,
        knock_out_prob=ko_hits / n_paths,
    )
