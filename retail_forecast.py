import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# Past data
past_quarters = ['2025Q1', '2025Q2', '2025Q3', '2025Q4']
revenue = [25, 27, 24, 29]
cogs_pct = 0.65
fixed = 2.5

cogs = [r * cogs_pct for r in revenue]
total = [c + fixed for c in cogs]
profit = [r - t for r, t in zip(revenue, total)]

df_past = pd.DataFrame({
    "Quarter": past_quarters,
    "Sales": revenue,
    "Total Cost": total,
    "Profit": profit
})


# Forecast
next_q = ['2026Q1', '2026Q2', '2026Q3', '2026Q4']
growth = [0.05, 0.10, -0.05, 0.15]

base_sales = [29 * (1 + g) for g in growth]
base_cogs = [s * cogs_pct * 1.02 for s in base_sales]
base_total = [c + fixed * 1.02 for c in base_cogs]
base_profit = [s - t for s, t in zip(base_sales, base_total)]

annual_profit = sum(base_profit)
operating_margin = annual_profit / sum(base_sales) * 100
avg_quarter_profit = annual_profit / 4


# Inflation sensitivity
infl_levels = [0.05, 0.08, 0.12]
results = []

for infl in infl_levels:
    new_cogs = [s * cogs_pct * (1 + infl) for s in base_sales]
    new_total = [c + fixed * (1 + infl) for c in new_cogs]
    new_profit = [s - t for s, t in zip(base_sales, new_total)]

    drop = (annual_profit - sum(new_profit)) / annual_profit * 100
    be = (fixed * (1 + infl)) / (1 - cogs_pct * (1 + infl))

    results.append({
        "Inflation %": int(infl * 100),
        "Total Profit": round(sum(new_profit), 2),
        "Profit Drop %": round(drop, 1),
        "Break-even Sales": round(be, 2)
    })

df_sensitivity = pd.DataFrame(results)


# Plot
plt.figure(figsize=(10,6))

for infl in infl_levels:
    new_cogs = [s * cogs_pct * (1 + infl) for s in base_sales]
    new_total = [c + fixed * (1 + infl) for c in new_cogs]
    new_profit = [s - t for s, t in zip(base_sales, new_total)]
    plt.plot(next_q, new_profit, marker='o', label=f"{int(infl*100)}%")

plt.plot(next_q, base_profit, marker='o', linestyle='--', label="Low infl (2%)")

plt.title("Profit vs Inflation")
plt.ylabel("Profit")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("profit_chart.png")
plt.close()


# Export to Excel
with pd.ExcelWriter("retail_analysis.xlsx") as writer:
    df_past.to_excel(writer, sheet_name="Past Performance", index=False)
    df_sensitivity.to_excel(writer, sheet_name="Inflation Sensitivity", index=False)


# HTML Report
html = f"""
<html>
<head>
<title>Retail Inflation Analysis</title>
<style>
body {{ font-family: Arial; margin:40px; background:#f7f7f7; }}
h1 {{ color:#222; }}
table {{ border-collapse: collapse; width: 80%; }}
th, td {{ border:1px solid #ccc; padding:8px; text-align:center; }}
th {{ background:#2f5d9f; color:white; }}
.section {{ background:white; padding:20px; margin-bottom:30px; }}
</style>
</head>
<body>

<h1>Retail Inflation Impact Study</h1>

<div class="section">
<h2>About the Model</h2>
<p>This model simulates a mid-sized retail business to analyze how inflation impacts profitability and break-even levels.</p>
</div>

<div class="section">
<h2>Past Performance</h2>
{df_past.to_html(index=False)}
</div>

<div class="section">
<h2>Base Case Summary (Low Inflation ~2%)</h2>
<ul>
<li>Projected Annual Profit: ₹{round(annual_profit,2)} Cr</li>
<li>Operating Margin: {round(operating_margin,1)}%</li>
<li>Average Quarterly Profit: ₹{round(avg_quarter_profit,2)} Cr</li>
</ul>
</div>

<div class="section">
<h2>Inflation Sensitivity</h2>
{df_sensitivity.to_html(index=False)}
</div>

<div class="section">
<h2>Model Assumptions</h2>
<ul>
<li>COGS fixed at 65% of revenue</li>
<li>Fixed operating cost = ₹2.5 Cr per quarter</li>
<li>Revenue growth applied quarterly</li>
<li>Inflation impacts both COGS and fixed costs</li>
</ul>
</div>

<div class="section">
<h2>Key Takeaways</h2>
<ul>
<li>Retail margins are highly sensitive to cost inflation.</li>
<li>Higher inflation significantly raises break-even revenue.</li>
<li>Even small cost increases can materially impact profit.</li>
</ul>
</div>

<div class="section">
<h2>Chart</h2>
<img src="profit_chart.png" width="700">
</div>

<p>Made by Ranveer | Python + Financial Modeling</p>

</body>
</html>
"""

with open("retail_report.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Report ready. HTML and Excel files generated.")