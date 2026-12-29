"""Warm editorial HTML + SVG report for Barrier Option Pricer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import BarrierOptionSpec, BarrierPriceResult, bsm_vanilla_call, price_barrier_closed_form


def _barrier_svg(spec: BarrierOptionSpec) -> str:
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 60, 24, 24, 40
    spots = [spec.barrier + i * 3.0 for i in range(18)]
    do_px = [price_barrier_closed_form(BarrierOptionSpec(**{**spec.__dict__, "spot": s, "barrier_type": "down_and_out_call"})) for s in spots]
    van_px = [bsm_vanilla_call(s, spec.strike, spec.maturity, spec.rate, spec.vol) for s in spots]
    max_p = max(van_px) * 1.08 or 1.0

    def sx(s: float) -> float:
        return pad_l + ((s - spots[0]) / max(1e-6, spots[-1] - spots[0])) * (w - pad_l - pad_r)

    def sy(p: float) -> float:
        return pad_t + (1.0 - p / max_p) * (h - pad_t - pad_b)

    do_pts = " ".join(f"{sx(s):.1f},{sy(p):.1f}" for s, p in zip(spots, do_px))
    van_pts = " ".join(f"{sx(s):.1f},{sy(p):.1f}" for s, p in zip(spots, van_px))
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{van_pts}" fill="none" stroke="#15803d" stroke-width="2.2" stroke-dasharray="4,3"/>'
        f'<polyline points="{do_pts}" fill="none" stroke="#c2410c" stroke-width="2.8"/>'
        f'<text x="72" y="18" font-size="11" fill="#c2410c" font-weight="700">— Down-and-Out Call</text>'
        f'<text x="215" y="18" font-size="11" fill="#15803d" font-weight="700">--- Vanilla BSM Call</text>'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Spot Price ($) — Knock-Out Barrier H = ${spec.barrier:.0f}</text>'
        f'</svg>'
    )


def generate_html_report(spec: BarrierOptionSpec, res: BarrierPriceResult, output_path: Optional[Path] = None) -> str:
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Barrier Option Exotic Pricing Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
</style></head><body><div class="wrap">
<h1>Exotic Barrier Option Lab (Reiner-Rubinstein &amp; Brownian Bridge MC)</h1>
<div class="kpis">
  <div class="kpi"><div class="lbl">Closed-Form Price</div><div class="val">${res.closed_form_price:.3f}</div></div>
  <div class="kpi"><div class="lbl">Brownian-Bridge MC</div><div class="val">${res.mc_bridge_price:.3f}</div></div>
  <div class="kpi"><div class="lbl">Vanilla BSM Call</div><div class="val">${res.vanilla_price:.3f}</div></div>
  <div class="kpi"><div class="lbl">Knock-Out Prob</div><div class="val">{res.knock_out_prob * 100:.1f}%</div></div>
</div>
<h2>Down-and-Out vs Vanilla Call Profile</h2>
{_barrier_svg(spec)}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
