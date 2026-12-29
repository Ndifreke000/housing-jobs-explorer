"""Checks that the files rebuild exactly and that the written claims match the data."""

import json
import re
import sys
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import analyze_relationship  # noqa: E402
import create_excel_dashboard  # noqa: E402
import create_interactive_dashboard  # noqa: E402
import generate_dummy_data  # noqa: E402

CSV_FILES = sorted(p.name for p in ROOT.glob('*.csv'))


@pytest.fixture(scope='module')
def built(tmp_path_factory):
    """Rebuild everything in an empty folder."""
    folder = tmp_path_factory.mktemp('build')
    for module in (generate_dummy_data, analyze_relationship,
                   create_excel_dashboard, create_interactive_dashboard):
        module.HERE = folder
    generate_dummy_data.main()
    analyze_relationship.main()
    create_excel_dashboard.create_dashboard()
    create_interactive_dashboard.create_dashboard()
    return folder


def test_data_rebuilds_the_same(built):
    assert len(CSV_FILES) == 5
    for name in CSV_FILES:
        pd.testing.assert_frame_equal(pd.read_csv(built / name), pd.read_csv(ROOT / name))


def test_summary_is_up_to_date(built):
    assert json.loads((built / 'results/summary.json').read_text()) == \
        json.loads((ROOT / 'results/summary.json').read_text())


def test_overall_trend_reverses_inside_every_city(built):
    summary = json.loads((built / 'results/summary.json').read_text())
    assert summary['correlation_all_city_years'] < 0
    assert len(summary['correlation_within_city']) == 8
    assert min(summary['correlation_within_city'].values()) > 0
    # The rule written in the generator is about minus 1 percent per point
    gap = abs(summary['controlled_effect_percent_per_point'] + 1)
    assert gap < 2 * summary['controlled_effect_standard_error']


def test_workbook_charts_cover_all_rows(built):
    book = openpyxl.load_workbook(built / 'Nigeria_Unemployment_Housing_Analysis.xlsx')
    assert 'SYNTHETIC' in book['Dashboard']['A1'].value
    scatter = book['Correlation Analysis']
    assert scatter['A83'].value and not scatter['A84'].value
    assert scatter['G41'].value == pytest.approx(-0.54, abs=0.01)
    region = book['Regional Analysis']
    assert region['A8'].value and not region['A9'].value


def test_every_page_says_the_data_is_synthetic(built):
    pages = list(built.glob('*.html'))
    assert len(pages) == 4
    for page in pages:
        assert 'Synthetic Data' in page.read_text()


def test_readme_numbers(built):
    text = (ROOT / 'README.md').read_text()
    summary = json.loads((built / 'results/summary.json').read_text())
    for city, value in summary['correlation_within_city'].items():
        price = summary['price_million_2024'][city]
        assert re.search(rf'\| {city} \| {value:.2f} \|.*\| {price:.1f} \|', text), city
    assert f"{summary['correlation_all_city_years']:.2f}" in text
    assert f"{summary['transactions']:,}" in text
