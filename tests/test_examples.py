"""Exercise each calculator from its own skill folder using the published examples."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
DEMO = Path("examples") / "demo.csv"


def run_cli(skill, *options, source=DEMO):
    return subprocess.run(
        [sys.executable, "scripts/analyze.py", str(source), *options],
        cwd=SKILLS / f"shopify-{skill}",
        text=True,
        encoding="utf-8",
        capture_output=True,
        timeout=30,
    )


class ExampleTests(unittest.TestCase):
    def demo(self, skill, *options):
        result = run_cli(skill, *options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_daily_sales_bridge_includes_gains(self):
        report = self.demo("daily-analyst")
        self.assertEqual(report["change_pct"], -25)
        items = {r["sku"]: r for r in report["losses"] + report["gains"]}
        self.assertEqual(items["B"]["returns_effect"], -200)
        self.assertEqual(items["C"]["contribution_pct"], -20)
        self.assertEqual(sum(r["delta"] for r in items.values()), -500)

    def test_weekly_growth_still_misses_goal(self):
        report = self.demo("weekly-report", "--target", "24000")
        self.assertEqual(report["goal"]["attainment_pct"], 90)
        self.assertEqual(report["goal"]["sales_minus_target"], -2400)
        self.assertEqual(report["effects"]["order_rate"], -4800)
        self.assertEqual(sum(report["effects"].values()), 1600)

    def test_bundle_counts_baskets(self):
        report = self.demo("bundle-analyzer", "--min-orders", "2")
        self.assertEqual(report["orders"], 8)
        pair = next(p for p in report["pairs"] if {p["a"], p["b"]} == {"LID", "MUG"})
        self.assertEqual(pair["together"], 3)
        self.assertEqual(pair["support"], 3 / 8)
        self.assertEqual(pair["lift"], 1.5)

    def test_profit_withholds_total_when_a_cost_is_missing(self):
        report = self.demo("profit-analyzer")
        items = {r["sku"]: r for r in report["results"]}
        self.assertEqual(items["CUP"]["per_unit"], "10.00")
        self.assertEqual(items["BOX"]["after_ads"], "-10.00")
        self.assertIn("net_cogs", items["LID"]["missing_costs"])
        self.assertEqual(report["covered_contribution"], "145.00")
        self.assertIsNone(report["all_sku_contribution"])

    def test_ltv_window_boundary_and_incomplete_cohort(self):
        report = self.demo("ltv-analyzer")
        by_month = {c["first_month"]: c for c in report["cohorts"]}
        january = by_month["2025-01"]
        windows = {w["days"]: w for w in january["windows"]}
        self.assertEqual(windows[30]["contribution_per_customer"], "22.00")
        self.assertEqual(windows[60]["contribution_per_customer"], "34.00")
        self.assertEqual(windows[60]["repeat_rate"], 0.5)
        self.assertEqual(january["first_observed_recovery_days"], 60)
        march = {w["days"]: w for w in by_month["2025-03"]["windows"]}
        self.assertEqual(march[30]["status"], "incomplete")

    def test_reconciliation_distinguishes_missing_and_zero(self):
        report = self.demo("multistore-reconciliation")
        self.assertEqual((report["expected"], report["comparable"], report["matched"]), (8, 6, 5))
        exceptions = {r["status"]: r for r in report["exceptions"]}
        self.assertEqual(exceptions["mismatch"]["difference"], -45)
        self.assertIsNone(exceptions["ledger_blank"]["ledger_value"])
        self.assertEqual(exceptions["source_failed"]["ledger_value"], 0)
        self.assertIsNone(exceptions["source_failed"]["difference"])

    def test_inventory_respects_receipt_timing_and_pack_sizes(self):
        report = self.demo("inventory-forecast")
        items = {r["sku"]: r for r in report["items"]}
        self.assertEqual(items["A"]["first_shortage_day"], 6)
        self.assertEqual(items["A"]["raw_requirement"], 75)
        self.assertEqual(items["A"]["order_units"], 84)
        self.assertEqual(items["B"]["inbound_in_horizon"], 0)
        self.assertIsNone(items["C"]["order_units"])

    def test_google_ads_keeps_unverified_spend_separate(self):
        report = self.demo("google-ads-review", "--margin", "0.40", "--target", "0.10")
        period = report["periods"][0]
        self.assertEqual(period["excluded_cost"], 120)
        self.assertEqual(period["verified_totals"]["cost"], 750)
        self.assertAlmostEqual(period["verified_totals"]["roas"], 3.56)
        campaigns = {r["campaign_key"]: r for r in period["verified_campaigns"]}
        self.assertEqual(campaigns["generic"]["contribution_above_target"], -184)

    def test_email_campaign_effects_exclude_flows(self):
        groups = self.demo("email-performance")["groups"]
        change = groups["campaign"]["change"]
        self.assertEqual(change["click_rate_change_pp"], -1)
        self.assertEqual(change["volume_effect"], 1250)
        self.assertEqual(change["revenue_per_delivery_effect"], -2250)
        self.assertEqual(change["revenue_change"], -1000)
        self.assertEqual(groups["flow"]["change"]["revenue_change"], 260)

    def test_launch_uses_the_verified_window(self):
        report = self.demo("launch-tracker", "--linear-plan")
        items = {r["variant_key"]: r["performance"] for r in report["releases"]}
        self.assertIsNone(items["vase_tall"])
        self.assertEqual(items["tray_small"]["variance_to_linear_plan"], -9)
        self.assertEqual(items["tray_small"]["stock_shortfall_without_inbound"], 13)
        self.assertEqual(items["tray_large"]["final_variance_units"], 6)


class InvalidInputTests(unittest.TestCase):
    def assert_rejected(self, skill, edit, expected):
        with (SKILLS / f"shopify-{skill}" / DEMO).open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        edit(rows)
        with TemporaryDirectory() as folder:
            sample = Path(folder) / "invalid.csv"
            with sample.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            result = run_cli(skill, source=sample)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "")
        self.assertIn(expected, result.stderr.lower())

    def test_duplicate_sku_day(self):
        self.assert_rejected("daily-analyst", lambda rows: rows.append(rows[0]), "duplicate")

    def test_incomplete_week(self):
        self.assert_rejected("weekly-report", lambda rows: rows.pop(), "consecutive")

    def test_mixed_email_currencies(self):
        self.assert_rejected("email-performance", lambda rows: rows[0].update(currency="EUR"), "mixed currencies")

    def test_unknown_ad_reporting_status(self):
        self.assert_rejected("google-ads-review", lambda rows: rows[0].update(reporting_status="pending"), "reporting_status")


if __name__ == "__main__":
    unittest.main()
