"""Zero-dependency IFRS 17 Non-Life (P&C) Premium Allocation Approach (PAA) Engine.

Models the two core IFRS 17 P&C balance-sheet liabilities:
1. Liability for Remaining Coverage (LRC):
   - Unearned Premium Reserve minus unamortized Acquisition Cash Flows
   - Automatic Onerous Contract Test -> Loss Component if Expected Combined Ratio > 100%
2. Liability for Incurred Claims (LIC):
   - Undiscounted claim cash-flow payout pattern
   - Bottom-up IFRS 17 discount curve (risk-free + illiquidity premium)
   - Risk Adjustment (RA) via Cost-of-Capital (CoC) or Confidence-Level lognormal percentile
   - Insurance Service Result vs Insurance Finance Expense (P&L vs OCI interest-rate shift decomposition)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence


def norm_ppf_simple(conf: float) -> float:
    """Common actuarial standard normal quantiles with smooth fallback."""
    table = {0.75: 0.67449, 0.80: 0.84162, 0.85: 1.03643, 0.90: 1.28155, 0.95: 1.64485, 0.995: 2.57583}
    if conf in table:
        return table[conf]
    # Binary search using math.erf
    lo, hi = -5.0, 5.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        cdf = 0.5 * (1.0 + math.erf(mid / math.sqrt(2.0)))
        if cdf < conf:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def compute_lrc_paa(
    written_premium: float,
    earned_fraction: float,
    acquisition_cost_ratio: float = 0.14,
    expected_loss_ratio: float = 0.68,
    maintenance_expense_ratio: float = 0.10,
    ra_pct_of_claims: float = 0.06,
) -> Dict[str, Any]:
    """Compute IFRS 17 PAA Liability for Remaining Coverage (LRC) & Onerous Loss Component."""
    if not (0.0 <= earned_fraction <= 1.0):
        raise ValueError("earned_fraction must be between 0 and 1")
    unearned_prem = written_premium * (1.0 - earned_fraction)
    unamortized_dac = unearned_prem * acquisition_cost_ratio
    lrc_excluding_lc = unearned_prem - unamortized_dac

    # Fulfilment cash flows for remaining coverage
    expected_future_claims = unearned_prem * expected_loss_ratio
    expected_maint = unearned_prem * maintenance_expense_ratio
    ra_remaining = expected_future_claims * ra_pct_of_claims
    fcf_remaining = expected_future_claims + expected_maint + ra_remaining

    loss_component = max(0.0, fcf_remaining - lrc_excluding_lc)
    onerous = loss_component > 0.0
    expected_combined = expected_loss_ratio + maintenance_expense_ratio + acquisition_cost_ratio
    return {
        "unearned_premium": round(unearned_prem, 2),
        "unamortized_acquisition_cf": round(unamortized_dac, 2),
        "lrc_excluding_loss_component": round(lrc_excluding_lc, 2),
        "fulfilment_cf_remaining": round(fcf_remaining, 2),
        "loss_component": round(loss_component, 2),
        "total_lrc": round(lrc_excluding_lc + loss_component, 2),
        "is_onerous": onerous,
        "expected_combined_ratio_pct": round(expected_combined * 100.0, 2),
    }


def compute_lic_discounted(
    undiscounted_ibnr: float,
    payout_pattern: Sequence[float],
    risk_free_curve: Sequence[float],
    illiquidity_premium: float = 0.005,
    cv_reserve: float = 0.14,
    ra_confidence: float = 0.75,
    rate_shift_bps: float = 50.0,
) -> Dict[str, Any]:
    """Discount LIC cash flows under IFRS 17 bottom-up curve, compute Lognormal Confidence-Level RA & OCI shift."""
    if abs(sum(payout_pattern) - 1.0) > 1e-4:
        raise ValueError("payout_pattern must sum to 1.0")
    if len(risk_free_curve) < len(payout_pattern):
        raise ValueError("risk_free_curve must be at least as long as payout_pattern")

    schedule: List[Dict[str, float]] = []
    pv_bel = 0.0
    pv_bel_shifted = 0.0
    shift = rate_shift_bps / 10000.0

    for yr, w in enumerate(payout_pattern, start=1):
        cf = undiscounted_ibnr * w
        r_curr = risk_free_curve[yr - 1] + illiquidity_premium
        r_shft = max(0.0, r_curr + shift)
        # Mid-year payment timing (t = yr - 0.5)
        t = yr - 0.5
        df = (1.0 + r_curr) ** (-t)
        df_s = (1.0 + r_shft) ** (-t)
        pv = cf * df
        pv_s = cf * df_s
        pv_bel += pv
        pv_bel_shifted += pv_s
        schedule.append({
            "year": yr,
            "payout_pct": round(w * 100.0, 1),
            "undiscounted_cf": round(cf, 2),
            "discount_rate_pct": round(r_curr * 100.0, 2),
            "pv_bel": round(pv, 2),
        })

    # Confidence-level Risk Adjustment via fitted Lognormal distribution around PV BEL
    sigma_ln = math.sqrt(math.log(1.0 + cv_reserve * cv_reserve))
    mu_ln = math.log(max(1.0, pv_bel)) - 0.5 * sigma_ln * sigma_ln
    z_q = norm_ppf_simple(ra_confidence)
    quantile_val = math.exp(mu_ln + z_q * sigma_ln)
    risk_adjustment = max(0.0, quantile_val - pv_bel)

    discount_benefit = undiscounted_ibnr - pv_bel
    oci_rate_impact = pv_bel_shifted - pv_bel  # negative when rates rise (liability drops -> OCI gain)
    return {
        "undiscounted_lic": round(undiscounted_ibnr, 2),
        "discounted_bel": round(pv_bel, 2),
        "discounting_benefit": round(discount_benefit, 2),
        "risk_adjustment": round(risk_adjustment, 2),
        "ra_confidence_pct": round(ra_confidence * 100.0, 1),
        "total_lic": round(pv_bel + risk_adjustment, 2),
        "oci_impact_rate_shift": round(oci_rate_impact, 2),
        "rate_shift_bps": rate_shift_bps,
        "schedule": schedule,
    }


def run_ifrs17_paa_valuation() -> Dict[str, Any]:
    lrc_profitable = compute_lrc_paa(25_000_000.0, earned_fraction=0.45, expected_loss_ratio=0.66)
    lrc_onerous = compute_lrc_paa(8_000_000.0, earned_fraction=0.40, expected_loss_ratio=0.84)
    lic = compute_lic_discounted(
        undiscounted_ibnr=18_500_000.0,
        payout_pattern=[0.42, 0.26, 0.16, 0.10, 0.06],
        risk_free_curve=[0.041, 0.040, 0.039, 0.039, 0.040],
        illiquidity_premium=0.006,
        cv_reserve=0.14,
        ra_confidence=0.75,
        rate_shift_bps=50.0,
    )
    total_liability = lrc_profitable["total_lrc"] + lrc_onerous["total_lrc"] + lic["total_lic"]
    return {
        "lrc_profitable": lrc_profitable,
        "lrc_onerous": lrc_onerous,
        "lic": lic,
        "total_ifrs17_insurance_liability": round(total_liability, 2),
    }
