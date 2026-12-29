#!/usr/bin/env python3
"""Rebuild the data, the analysis, the workbook and every chart: python run_all.py"""

import analyze_relationship
import create_excel_dashboard
import create_interactive_dashboard
import generate_dummy_data


def main():
    generate_dummy_data.main()
    analyze_relationship.main()
    create_excel_dashboard.create_dashboard()
    create_interactive_dashboard.create_dashboard()


if __name__ == '__main__':
    main()
