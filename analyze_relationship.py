#!/usr/bin/env python3
"""
Does unemployment go with lower or higher house prices in the synthetic data?

The answer depends on how the rows are grouped, so this script measures it in
three ways, writes results/summary.json and draws simpsons_paradox.png.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
U, P = 'Unemployment_Rate', 'Average_Housing_Price_Naira'
INK, MUTED, GRID, DOT, LINE = '#1f2933', '#5f6b76', '#e4e7eb', '#9aa5b1', '#c2410c'


def controlled_effect(data):
    """
    Percent change in price for one more point of unemployment, comparing a city
    with itself and removing the shared year effects and each city's own growth.

    Returns the estimate and its standard error.
    """
    quarters = data.groupby(['City', 'Year', 'Date'], as_index=False)[[U, P]].mean()
    city = pd.get_dummies(quarters['City'], dtype=float)
    year = pd.get_dummies(quarters['Year'], dtype=float).iloc[:, 1:]
    growth = city.mul(quarters['Year'] - quarters['Year'].min(), axis=0).iloc[:, 1:]
    X = np.column_stack([quarters[U], city, year, growth])
    y = np.log(quarters[P].to_numpy())
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    left = y - X @ beta
    variance = left @ left / (len(y) - X.shape[1]) * np.linalg.inv(X.T @ X)
    return beta[0] * 100, float(np.sqrt(variance[0, 0])) * 100


def summarise(data, yearly):
    """All the numbers quoted in the README."""
    cities = yearly.groupby('City')
    means = cities[[U, P]].mean()
    effect, error = controlled_effect(data)
    by_year = data.groupby('Year')
    price = yearly.pivot(index='City', columns='Year', values=P)
    return {
        'rows': len(data),
        'city_years': len(yearly),
        'correlation_all_city_years': round(yearly[U].corr(yearly[P]), 2),
        'correlation_all_rows': round(data[U].corr(data[P]), 2),
        'correlation_between_city_averages': round(means[U].corr(means[P]), 2),
        'correlation_within_city': {
            name: round(g[U].corr(g[P]), 2) for name, g in cities},
        'controlled_effect_percent_per_point': round(effect, 1),
        'controlled_effect_standard_error': round(error, 1),
        'unemployment_by_year': by_year[U].mean().round(1).to_dict(),
        'price_million_by_year': (by_year[P].mean() / 1e6).round(1).to_dict(),
        'affordability_by_year': by_year['Affordability_Index'].mean().round(1).to_dict(),
        'price_change_2016_percent': ((price[2016] / price[2015] - 1) * 100).round(0).to_dict(),
        'price_change_2020_percent': ((price[2020] / price[2019] - 1) * 100).round(0).to_dict(),
        'price_million_2024': (price[2024] / 1e6).round(1).to_dict(),
        'transactions': int(data['Number_of_Transactions'].sum()),
        'quarters_in_2015': int(data.loc[data['Year'] == 2015, 'Date'].nunique()),
    }


def draw(yearly, summary):
    """The same 80 points twice: one line for all, then one line per city."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), sharex=True, sharey=True)
    within = summary['correlation_within_city']
    titles = [
        f"All cities together: prices fall\ncorrelation {summary['correlation_all_city_years']:.2f}",
        f"Each city on its own: prices rise\ncorrelation {min(within.values()):.2f} to {max(within.values()):.2f}",
    ]
    groups = [[('', yearly)], list(yearly.groupby('City'))]
    # Nudges in points, so that the names of nearby cities do not touch
    nudge = {'Enugu': 7, 'Benin City': -4, 'Kaduna': 3, 'Kano': -5, 'Abuja': 8}
    for ax, title, parts in zip(axes, titles, groups):
        ax.scatter(yearly[U], yearly[P] / 1e6, s=34, color=DOT, edgecolor='white', linewidth=0.8)
        for name, part in parts:
            slope, start = np.polyfit(part[U], part[P] / 1e6, 1)
            x = np.array([part[U].min(), part[U].max()])
            ax.plot(x, start + slope * x, color=LINE, linewidth=2, solid_capstyle='round')
            ax.annotate(name, (x[1], start + slope * x[1]), xytext=(5, nudge.get(name, 0)),
                        textcoords='offset points', va='center', fontsize=9, color=INK,
                        path_effects=[effects.withStroke(linewidth=3, foreground='white')])
        ax.set_title(title, loc='left', fontsize=12, color=INK)
        ax.set_xlabel('Unemployment rate (%)', color=MUTED)
        ax.grid(color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED, length=0)
        ax.spines[:].set_visible(False)
    axes[0].set_ylabel('Average house price (million naira)', color=MUTED)
    axes[0].set_xlim(6, 20.5)
    axes[0].set_ylim(0, 110)
    fig.text(0.01, 0.01, 'Synthetic data made by a script, not real Nigerian figures. '
             'Each dot is one city in one year, 2015 to 2024.', fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(HERE / 'simpsons_paradox.png', dpi=130)
    plt.close(fig)


def main():
    data = pd.read_csv(HERE / 'nigeria_unemployment_housing_data.csv')
    yearly = pd.read_csv(HERE / 'correlation_analysis.csv')
    summary = summarise(data, yearly)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    draw(yearly, summary)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    main()
