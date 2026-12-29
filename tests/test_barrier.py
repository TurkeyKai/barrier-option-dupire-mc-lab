"""Unit tests for barrier_lab."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from barrier_lab import (
    BarrierOptionSpec,
    bsm_vanilla_call,
    generate_html_report,
    price_barrier_closed_form,
    price_barrier_mc_bridge,
)


class TestBarrierLab(unittest.TestCase):
    def test_in_out_parity_exact_for_both_barrier_regimes(self) -> None:
        for h in (85.0, 105.0):
            s_do = BarrierOptionSpec(spot=110.0, strike=100.0, barrier=h, barrier_type="down_and_out_call")
            s_di = BarrierOptionSpec(spot=110.0, strike=100.0, barrier=h, barrier_type="down_and_in_call")
            c_do = price_barrier_closed_form(s_do)
            c_di = price_barrier_closed_form(s_di)
            van = bsm_vanilla_call(110.0, 100.0, 1.0, 0.04, 0.25)
            self.assertAlmostEqual(c_do + c_di, van, places=8)

    def test_brownian_bridge_mc_agrees_with_reiner_rubinstein(self) -> None:
        spec = BarrierOptionSpec(spot=100.0, strike=100.0, barrier=85.0)
        res = price_barrier_mc_bridge(spec, n_paths=4000, n_steps=50, seed=42)
        self.assertLess(abs(res.mc_bridge_price - res.closed_form_price), 3.0 * res.mc_std_error + 0.15)

    def test_spot_at_or_below_barrier_knocks_out_immediately(self) -> None:
        self.assertEqual(price_barrier_closed_form(BarrierOptionSpec(spot=85.0, barrier=85.0, barrier_type="down_and_out_call")), 0.0)
        van = bsm_vanilla_call(85.0, 100.0, 1.0, 0.04, 0.25)
        self.assertAlmostEqual(price_barrier_closed_form(BarrierOptionSpec(spot=85.0, barrier=85.0, barrier_type="down_and_in_call")), van, places=8)

    def test_very_low_barrier_converges_to_vanilla_call(self) -> None:
        c_do = price_barrier_closed_form(BarrierOptionSpec(spot=100.0, strike=100.0, barrier=10.0))
        van = bsm_vanilla_call(100.0, 100.0, 1.0, 0.04, 0.25)
        self.assertAlmostEqual(c_do, van, places=6)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            price_barrier_closed_form(BarrierOptionSpec(barrier_type="unknown"))
        with self.assertRaises(ValueError):
            price_barrier_closed_form(BarrierOptionSpec(vol=-0.2))

    def test_warm_svg_html_report_generation(self) -> None:
        spec = BarrierOptionSpec()
        res = price_barrier_mc_bridge(spec, n_paths=500, n_steps=20, seed=7)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "barrier.html"
            doc = generate_html_report(spec, res, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Barrier Option", doc)


if __name__ == "__main__":
    unittest.main()
