"""CLI for Barrier Option Exotic Pricing Lab."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import BarrierOptionSpec, price_barrier_mc_bridge
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Exotic Barrier Option Pricer (Closed-Form + Brownian Bridge MC)")
    parser.add_argument("--paths", type=int, default=3000)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    spec = BarrierOptionSpec()
    res = price_barrier_mc_bridge(spec, n_paths=args.paths)
    print(f"=== Exotic Barrier Option Lab (S=100, K=100, H=85, T=1Y) ===")
    print(f"  Down-and-Out Call: ClosedForm=${res.closed_form_price:.4f} | BridgeMC=${res.mc_bridge_price:.4f} (±{res.mc_std_error:.4f}) | Vanilla=${res.vanilla_price:.4f} | P(KO)={res.knock_out_prob*100:.1f}%")
    if args.report is not None:
        generate_html_report(spec, res, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
