# IFRS 17 Non-Life (P&C) PAA & LIC Reserving Lab (`ifrs17-pc-paa-lic-reserving-lab`)

> **Zero-dependency Python IFRS 17 Property & Casualty actuarial valuation engine** implementing the **Premium Allocation Approach (PAA)**: computes **Liability for Remaining Coverage (LRC)** with automatic onerous-contract **Loss Component** testing, **Liability for Incurred Claims (LIC)** with bottom-up risk-free + illiquidity discount curves, **Lognormal Confidence-Level Risk Adjustment (RA)**, and **+50bps OCI interest-rate impact**.
>
> **零依赖 IFRS 17 财险保费分配法（PAA）与已发生赔款负债（LIC）精算引擎**：完整实现未到期责任负债（LRC）与亏损合同测试（Loss Component）、自下而上折现曲线（无风险利率 + 流动性溢价）、置信水平风险调整（RA）及利率变动 OCI 影响测算。

---

## Quick Start / 快速上手
```bash
PYTHONPATH=src python3 -m ifrs17_paa.cli --out-html docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
