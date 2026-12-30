"""Warm editorial SVG HTML report generator for IFRS 17 P&C PAA & LIC Reserving Lab."""

from __future__ import annotations

from typing import Any, Dict

SHELL = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>{title}</title>\n<style>\n  :root {{\n    --bg: #fbf7f0;\n    --card: #fffdf8;\n    --ink: #241f1a;\n    --muted: #6c6258;\n    --accent: #b85d2b;\n    --accent2: #2d6a4f;\n    --border: #e6dccf;\n  }}\n  * {{ box-sizing: border-box; }}\n  body {{\n    margin: 0; padding: 32px 18px;\n    background: var(--bg); color: var(--ink);\n    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;\n    line-height: 1.6;\n  }}\n  .wrap {{ max-width: 980px; margin: 0 auto; }}\n  header {{ border-bottom: 2px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}\n  .eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; font-size: 12px; color: var(--accent); font-weight: 700; }}\n  h1 {{ margin: 6px 0 8px; font-size: 30px; }}\n  .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}\n  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 14px; margin: 22px 0; }}\n  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }}\n  .kpi .lbl {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}\n  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: var(--ink); }}\n  .kpi .note {{ font-size: 12px; color: var(--accent2); margin-top: 2px; }}\n  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; margin-bottom: 20px; }}\n  h2 {{ margin: 0 0 12px; font-size: 19px; color: var(--accent); }}\n  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}\n  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}\n  th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; }}\n  .memo {{ white-space: pre-wrap; background: #f6efe4; padding: 16px; border-left: 4px solid var(--accent); border-radius: 8px; font-size: 14px; }}\n  footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <header>\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{title}</h1>\n    <p class="sub">{subtitle}</p>\n  </header>\n  <section class="kpis">{kpi_html}</section>\n  {body_html}\n  <footer>Generated with zero-dependency Python · Kai Teng (TurkeyKai) Quantitative &amp; Actuarial Portfolio</footer>\n</div>\n</body>\n</html>\n'


def build_lic_svg(schedule: list[dict]) -> str:
    w, h = 860, 220
    pad_l, pad_b = 58, 36
    max_v = max(r["undiscounted_cf"] for r in schedule) or 1.0
    bw = (w - pad_l - 24) / len(schedule)
    parts = [f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-18}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>']
    for i, r in enumerate(schedule):
        h_u = (r["undiscounted_cf"] / max_v) * 140.0
        h_d = (r["pv_bel"] / max_v) * 140.0
        x = pad_l + i * bw + 18
        parts.append(f'<rect x="{x:.1f}" y="{h-pad_b-h_u:.1f}" width="{(bw-44)/2:.1f}" height="{h_u:.1f}" rx="4" fill="#cbbba7"/>')
        parts.append(f'<rect x="{x+(bw-44)/2+6:.1f}" y="{h-pad_b-h_d:.1f}" width="{(bw-44)/2:.1f}" height="{h_d:.1f}" rx="4" fill="#b85d2b"/>')
        parts.append(f'<text x="{x+(bw-38)/2:.1f}" y="{h-14}" text-anchor="middle" font-size="11" fill="#6c6258">Year {r["year"]} ({r["payout_pct"]}%)</text>')
    parts.append('<text x="72" y="24" font-size="12" fill="#6c6258">Taupe: Undiscounted Cash Flow</text>')
    parts.append('<text x="275" y="24" font-size="12" font-weight="700" fill="#b85d2b">Terracotta: IFRS 17 Discounted PV BEL</text>')
    return f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#f9f4eb;border-radius:10px">' + "".join(parts) + "</svg>"


def render_html_report(res: Dict[str, Any]) -> str:
    lic = res["lic"]
    on = res["lrc_onerous"]
    pr = res["lrc_profitable"]
    kpis = [
        ("Total IFRS 17 Liability", f"${res['total_ifrs17_insurance_liability']/1e6:.2f}M", "LRC (2 groups) + LIC"),
        ("Discounted LIC (BEL+RA)", f"${lic['total_lic']/1e6:.2f}M", f"Discount relief ${lic['discounting_benefit']/1e6:.2f}M"),
        ("Risk Adjustment (75% CL)", f"${lic['risk_adjustment']/1e6:.2f}M", f"OCI +50bp shift: ${lic['oci_impact_rate_shift']:,.0f}"),
        ("Onerous Loss Component", f"${on['loss_component']:,.0f}", f"Onerous CR {on['expected_combined_ratio_pct']:.1f}%"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="note">{c}</div></div>'
        for a, b, c in kpis
    )
    rows = "".join(
        f"<tr><td>Year {r['year']}</td><td>{r['payout_pct']:.1f}%</td><td>${r['undiscounted_cf']:,.2f}</td><td>{r['discount_rate_pct']:.2f}%</td><td><b>${r['pv_bel']:,.2f}</b></td></tr>"
        for r in lic["schedule"]
    )
    body = f"""
  <div class="card">
    <h2>IFRS 17 LIC Payout Pattern: Undiscounted vs Bottom-Up Discounted PV BEL</h2>
    {build_lic_svg(lic["schedule"])}
  </div>
  <div class="card">
    <h2>LIC Cash-Flow Discounting Schedule</h2>
    <table>
      <tr><th>Payout Year</th><th>Pattern %</th><th>Undiscounted CF</th><th>Discount Rate (RF + ILP)</th><th>Discounted PV BEL</th></tr>
      {rows}
    </table>
  </div>
  <div class="card">
    <h2>LRC Cohort Onerous Test (Profitable vs Onerous Group)</h2>
    <table>
      <tr><th>Cohort</th><th>Unearned Prem</th><th>LRC excl. LC</th><th>Loss Component</th><th>Total LRC</th><th>Onerous?</th></tr>
      <tr><td>Profitable Auto</td><td>${pr['unearned_premium']:,.0f}</td><td>${pr['lrc_excluding_loss_component']:,.0f}</td><td>${pr['loss_component']:,.0f}</td><td><b>${pr['total_lrc']:,.0f}</b></td><td>{pr['is_onerous']}</td></tr>
      <tr><td>Onerous Property</td><td>${on['unearned_premium']:,.0f}</td><td>${on['lrc_excluding_loss_component']:,.0f}</td><td><b>${on['loss_component']:,.0f}</b></td><td><b>${on['total_lrc']:,.0f}</b></td><td><b>{on['is_onerous']}</b></td></tr>
    </table>
  </div>
"""
    return SHELL.format(
        eyebrow="Actuarial Science · IFRS 17 Non-Life P&amp;C Valuation",
        title="IFRS 17 P&amp;C PAA (LRC + LIC) Valuation Report",
        subtitle="Premium Allocation Approach, onerous contract loss component test, bottom-up LIC discounting, and 75th-percentile Risk Adjustment.",
        kpi_html=kpi_html,
        body_html=body,
    )
