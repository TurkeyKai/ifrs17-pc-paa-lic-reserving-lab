import unittest
from ifrs17_paa.engine import compute_lic_discounted, compute_lrc_paa, run_ifrs17_paa_valuation
from ifrs17_paa.report import render_html_report


class TestIFRS17PAA(unittest.TestCase):
    def test_profitable_cohort_has_zero_loss_component(self):
        lrc = compute_lrc_paa(10_000_000.0, earned_fraction=0.5, expected_loss_ratio=0.60)
        self.assertFalse(lrc["is_onerous"])
        self.assertEqual(lrc["loss_component"], 0.0)

    def test_onerous_cohort_triggers_loss_component(self):
        lrc = compute_lrc_paa(10_000_000.0, earned_fraction=0.5, expected_loss_ratio=0.88)
        self.assertTrue(lrc["is_onerous"])
        self.assertGreater(lrc["loss_component"], 0.0)

    def test_discounting_reduces_bel_below_undiscounted(self):
        lic = compute_lic_discounted(10_000_000.0, [0.5, 0.3, 0.2], [0.04, 0.04, 0.04])
        self.assertLess(lic["discounted_bel"], lic["undiscounted_lic"])
        self.assertGreater(lic["discounting_benefit"], 0.0)

    def test_higher_confidence_yields_larger_risk_adjustment(self):
        l75 = compute_lic_discounted(10_000_000.0, [0.5, 0.3, 0.2], [0.04, 0.04, 0.04], ra_confidence=0.75)
        l90 = compute_lic_discounted(10_000_000.0, [0.5, 0.3, 0.2], [0.04, 0.04, 0.04], ra_confidence=0.90)
        self.assertGreater(l90["risk_adjustment"], l75["risk_adjustment"])

    def test_positive_rate_shift_reduces_lic_liability(self):
        lic = compute_lic_discounted(10_000_000.0, [0.4, 0.3, 0.2, 0.1], [0.04]*4, rate_shift_bps=100.0)
        self.assertLess(lic["oci_impact_rate_shift"], 0.0)

    def test_bad_payout_pattern_raises(self):
        with self.assertRaises(ValueError):
            compute_lic_discounted(1_000_000.0, [0.5, 0.2], [0.04, 0.04])

    def test_invalid_earned_fraction_raises(self):
        with self.assertRaises(ValueError):
            compute_lrc_paa(1_000_000.0, earned_fraction=1.2)

    def test_html_report_renders_svg_and_tables(self):
        html = render_html_report(run_ifrs17_paa_valuation())
        self.assertIn("<svg", html)
        self.assertIn("IFRS 17", html)


if __name__ == "__main__":
    unittest.main()
