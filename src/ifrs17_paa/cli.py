"""CLI entrypoint for IFRS 17 P&C PAA & LIC Reserving Lab."""

from __future__ import annotations

import argparse
import os
from ifrs17_paa.engine import run_ifrs17_paa_valuation
from ifrs17_paa.report import render_html_report


def main() -> None:
    parser = argparse.ArgumentParser(description="IFRS 17 P&C PAA (LRC + LIC) Valuation Engine")
    parser.add_argument("--out-html", default="docs/sample_report.html")
    args = parser.parse_args()

    res = run_ifrs17_paa_valuation()
    os.makedirs(os.path.dirname(args.out_html) or ".", exist_ok=True)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(render_html_report(res))
    print(f"IFRS 17 PAA complete: TotalLiab=${res['total_ifrs17_insurance_liability']:,.0f}, LIC=${res['lic']['total_lic']:,.0f}, LC=${res['lrc_onerous']['loss_component']:,.0f}")


if __name__ == "__main__":
    main()
