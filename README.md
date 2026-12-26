# PhonePe Digital Payments Analysis

How digital payments grew in India between 2018 and 2026: how fast, where, for what, and where shops are missing. Includes a Streamlit dashboard and SQL scripts.

**Tools:** Python (pandas, SciPy, Matplotlib, Plotly), Streamlit, PostgreSQL  **Data:** [PhonePe Pulse](https://github.com/PhonePe/pulse) (CDLA-Permissive-2.0)  **Brief:** [09_PhonePe_Digital_Payments](https://github.com/edusatyaki/DataAnalyticsProjrectIdeas/tree/main/09_PhonePe_Digital_Payments)

## Dashboard

![Dashboard](charts/dashboard.png)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Main results

1. **Value grew from ₹1.6 to ₹155.4 lakh crore between 2018 and 2025,** about 92% a year on average. Growth is slowing: 37% in 2024 and 20% in 2025.
2. **Payments are becoming smaller and more routine.** The average payment fell from ₹1,827 in 2020 to ₹1,209 in 2025.
3. **Shops now take 62% of transactions,** up from 43% in 2021.
4. **Five states hold 53% of the value.** Bengaluru Urban alone handles ₹7.9 lakh crore, more than twice the next district.
5. **The North-East grows fastest:** a median of 29% in 2025, against 19% elsewhere.
6. **The Q4 "festive peak" is mostly just growth.** Q4 has 28.6% of annual value and Q1 has 21.6%. With the growth trend removed, no quarter stands out (p = 0.63).

![Maps](charts/03_maps.png)

## Where are merchants missing?

There are two different answers, depending on the goal.

| Goal | Where | Why |
|---|---|---|
| **Coverage** | Ladakh (88 users per merchant), Lakshadweep (47), Meghalaya (45) | The India average is 14 |
| **Volume** | Tamil Nadu, Andhra Pradesh, Karnataka, Gujarat | 3.9 to 4.7 lakh extra merchants each would bring them to the India average |

![Merchant gap](charts/06_merchant_gap.png)

## Checks and tests

- District counts add up to state counts in **all 1,224 state-quarters**.
- No missing quarters, no duplicates and no negative values.
- The SQL scripts and the Python notebook give the same results ([SQL output](outputs/sql_results.txt)).

| Question | Test | Result | Answer |
|---|---|---|---|
| Does the North-East grow faster? | Mann-Whitney | 29% vs 19%, p ≈ 1e-5 | Yes |
| Is there a season effect after removing growth? | ANOVA | −1.4% to +1.0%, p = 0.63 | Not found |
| Is payment size linked to users per merchant? | Spearman | ρ = 0.26, p = 0.13 | Not found |

## Recommendations

1. **Run two merchant programmes:** one for coverage in remote places, one for volume in the four large states above.
2. **Invest in the North-East** while it is growing quickly, with regional-language support.
3. **Build for small payments:** soundboxes, small credit and simple merchant tools.
4. **Plan capacity from the growth trend,** not from an assumed Q4 peak.
5. **Protect the largest districts.** Ten of 783 hold 18% of the value.

## Files

| File | What it holds |
|---|---|
| [`phonepe_analysis.ipynb`](phonepe_analysis.ipynb) | Full analysis |
| [`app.py`](app.py) | Streamlit dashboard |
| [`sql/`](sql/) | PostgreSQL schema, load script and 7 queries |
| `scripts/flatten_pulse.py` | Turns PhonePe's JSON files into these CSVs (from the brief's repository) |
| `data/`, `charts/`, `outputs/` | Data, 8 images, result tables and an interactive map |

To run the SQL: `createdb phonepe && psql -d phonepe -f sql/01_schema_load.sql && psql -d phonepe -f sql/02_analysis.sql`

## Limitations

- PhonePe is one app, not all UPI payments.
- Registered users are not the same as active users.
- 2026 covers the first half only, so yearly comparisons stop at 2025.

**Map:** state boundaries were merged from the district map in [udit-001/india-maps-data](https://github.com/udit-001/india-maps-data) and simplified for display.
