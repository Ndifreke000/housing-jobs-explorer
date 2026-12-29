# Unemployment and house prices: one trap to avoid

**All the data here is synthetic.** A script made it for eight Nigerian cities, 2015 to 2024. It shows a method. It says nothing about the real Nigerian housing market, so do not use it for buying, lending or policy.

An overall trend can hide the opposite trend inside every group. This project shows that with an Excel workbook, interactive charts and a short analysis in Python.

![Two charts of the same 80 points. All cities together, prices fall as unemployment rises. In each city on its own, they rise together.](simpsons_paradox.png)

## What the data shows

Each point is one city in one year, so there are 80.

- **All cities together:** the correlation between unemployment and price is **-0.54**. Prices seem to fall as unemployment rises.
- **Each city on its own:** the correlation is positive in all eight, from **0.36 to 0.58**.

| City | Correlation inside the city | Average unemployment (%) | 2024 price (million naira) |
|---|---|---|---|
| Lagos | 0.58 | 10.7 | 102.6 |
| Abuja | 0.57 | 9.0 | 84.2 |
| Benin City | 0.46 | 13.6 | 32.2 |
| Enugu | 0.45 | 13.8 | 33.2 |
| Ibadan | 0.43 | 12.7 | 39.4 |
| Port Harcourt | 0.41 | 12.3 | 50.8 |
| Kano | 0.37 | 15.6 | 24.5 |
| Kaduna | 0.36 | 16.6 | 26.7 |

A trend that reverses when you split the groups is called **Simpson's paradox**. There are two reasons for it here:

1. **Cities differ.** Lagos and Abuja were given high prices and low unemployment. Comparing cities pulls the overall line down. Between the eight city averages, the correlation is -0.85.
2. **Time moves both.** Inside a city, prices grow every year and unemployment also rises until 2020. They go up together without one causing the other.

So the positive trend inside each city is not the true effect either. The script has a known rule: one more point of unemployment lowers the price by about 1%. When the analysis compares each city with itself, and removes the shared year effects and each city's own growth, it finds -1.1% per point (standard error 0.2). That is close to the rule.

The lesson: ask what else differs between groups, and what else changes over time, before trusting a trend.

An earlier version of this page claimed a correlation of -0.72 and gave advice to buyers, banks and policy makers. The data did not support either, and both are gone.

## Run it

You need Python 3.12.

```bash
git clone https://github.com/Ndifreke000/Nigeria-Unemployment-vs-Housing-Prices-.git
cd Nigeria-Unemployment-vs-Housing-Prices-
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run_all.py
```

This rebuilds the data, the workbook and every chart in under a minute. The random seed is fixed, so the data comes out the same each time. To run the tests: `python -m pytest`.

## Files

| File | What it is |
|---|---|
| `Nigeria_Unemployment_Housing_Analysis.xlsx` | Workbook with seven sheets and seven charts |
| `Nigeria_Unemployment_Housing_Dashboard.html` | Eight charts on one page |
| `Correlation_Scatter_Analysis.html` | All points, with a line for each city and one overall |
| `Detailed_Trend_Analysis.html`, `City_Evolution_Analysis.html` | Changes over time |
| `results/summary.json` | Every number quoted above |
| `nigeria_unemployment_housing_data.csv` | The full data: 1,640 rows |
| The other four CSV files | Summaries by city, region and property type |

To use an HTML file, download it and open it in a browser. The charts need an internet connection.

## Columns in the full data

| Column | Meaning |
|---|---|
| `Date`, `Year`, `Quarter` | Time of the made-up measurement |
| `City`, `Region` | One of eight cities, and its region |
| `Property_Type` | One of five types. Each is a fixed multiple of the city price |
| `Unemployment_Rate` | Percent, 6.51 to 19.96 |
| `Average_Housing_Price_Naira` | Price, 9.0 to 131.3 million naira |
| `Number_of_Transactions` | Sales count, 213,876 in total |
| `Average_Income_Naira` | Yearly income |
| `Affordability_Index` | Income divided by price, times 100. Higher is more affordable |
| `Price_per_SqM` | Price divided by a random floor size |

## Limits

- The patterns are the ones written into the script, such as lower prices in 2016 and 2020. They are not findings.
- Dates move in steps of 90 days, so 2015 has five of them and every other year has four. Transaction totals for 2015 are too high because of this.
- Five property types share one city price, so the 1,640 rows are not 1,640 separate measurements. That is why the analysis uses 80 yearly points.
