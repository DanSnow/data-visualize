#!/usr/bin/env python3
"""
Data Explorer - Quick data profiling and exploration script

This script provides comprehensive data profiling for CSV, Excel, Parquet, and JSON files.
It outputs structured information about the dataset that can be used to plan visualizations.

Usage:
    python explore_data.py <data_file>
    python explore_data.py data.csv
    python explore_data.py sales.xlsx
    python explore_data.py metrics.parquet

Output includes:
- Data shape (rows × columns)
- Column types and schema
- Summary statistics for numeric columns
- Value counts for categorical columns
- Missing data analysis
- Date ranges for temporal columns
- Sample rows
"""

import sys
from pathlib import Path
import polars as pl


def detect_file_type(file_path):
    """Detect file type from extension."""
    suffix = Path(file_path).suffix.lower()
    type_map = {
        '.csv': 'csv',
        '.xlsx': 'excel',
        '.xls': 'excel',
        '.parquet': 'parquet',
        '.json': 'json'
    }
    return type_map.get(suffix)


def read_data(file_path):
    """Read data file into Polars DataFrame."""
    file_type = detect_file_type(file_path)

    if file_type == 'csv':
        return pl.read_csv(file_path)
    elif file_type == 'excel':
        return pl.read_excel(file_path)
    elif file_type == 'parquet':
        return pl.read_parquet(file_path)
    elif file_type == 'json':
        return pl.read_json(file_path)
    else:
        raise ValueError(f"Unsupported file type: {Path(file_path).suffix}")


def analyze_schema(df):
    """Analyze data schema and types."""
    print("\n" + "=" * 80)
    print("DATA SCHEMA")
    print("=" * 80)

    print(f"\nShape: {df.height:,} rows × {df.width} columns\n")

    # Group columns by type
    numeric_cols = [col for col in df.columns if df.schema[col] in [pl.Int8, pl.Int16, pl.Int32, pl.Int64, pl.Float32, pl.Float64]]
    string_cols = [col for col in df.columns if df.schema[col] == pl.Utf8]
    date_cols = [col for col in df.columns if df.schema[col] in [pl.Date, pl.Datetime]]
    bool_cols = [col for col in df.columns if df.schema[col] == pl.Boolean]

    print(f"Column Type Breakdown:")
    print(f"  - Numeric: {len(numeric_cols)}")
    print(f"  - Text: {len(string_cols)}")
    print(f"  - Date/Time: {len(date_cols)}")
    print(f"  - Boolean: {len(bool_cols)}")

    print(f"\nColumn Details:")
    for col in df.columns:
        dtype = df.schema[col]
        print(f"  - {col:30s} {str(dtype):15s}")


def analyze_numeric_columns(df):
    """Analyze numeric columns with summary statistics."""
    numeric_cols = [col for col in df.columns if df.schema[col] in [pl.Int8, pl.Int16, pl.Int32, pl.Int64, pl.Float32, pl.Float64]]

    if not numeric_cols:
        return

    print("\n" + "=" * 80)
    print("NUMERIC COLUMNS ANALYSIS")
    print("=" * 80 + "\n")

    stats = df.select(numeric_cols).describe()
    print(stats)


def analyze_categorical_columns(df, max_categories=20):
    """Analyze categorical (text) columns."""
    string_cols = [col for col in df.columns if df.schema[col] == pl.Utf8]

    if not string_cols:
        return

    print("\n" + "=" * 80)
    print("CATEGORICAL COLUMNS ANALYSIS")
    print("=" * 80)

    for col in string_cols:
        unique_count = df.select(col).unique().height
        null_count = df[col].null_count()

        print(f"\n{col}:")
        print(f"  Unique values: {unique_count:,}")
        print(f"  Null values: {null_count:,}")

        # Show value counts if reasonable number of categories
        if unique_count <= max_categories and unique_count > 0:
            value_counts = (
                df.group_by(col)
                .len()
                .sort("len", descending=True)
                .head(10)
            )
            print(f"  Top values:")
            for row in value_counts.iter_rows():
                print(f"    - {row[0]}: {row[1]:,}")
        elif unique_count > max_categories:
            print(f"  (Too many unique values to display - showing top 5)")
            value_counts = (
                df.group_by(col)
                .len()
                .sort("len", descending=True)
                .head(5)
            )
            for row in value_counts.iter_rows():
                print(f"    - {row[0]}: {row[1]:,}")


def analyze_temporal_columns(df):
    """Analyze date/datetime columns."""
    date_cols = [col for col in df.columns if df.schema[col] in [pl.Date, pl.Datetime]]

    if not date_cols:
        return

    print("\n" + "=" * 80)
    print("TEMPORAL COLUMNS ANALYSIS")
    print("=" * 80)

    for col in date_cols:
        min_date = df.select(col).min().item()
        max_date = df.select(col).max().item()
        null_count = df[col].null_count()

        print(f"\n{col}:")
        print(f"  Range: {min_date} to {max_date}")
        print(f"  Null values: {null_count:,}")


def analyze_missing_data(df):
    """Analyze missing data across all columns."""
    print("\n" + "=" * 80)
    print("MISSING DATA ANALYSIS")
    print("=" * 80 + "\n")

    null_counts = df.null_count()
    total_rows = df.height

    cols_with_nulls = []
    for col in df.columns:
        null_count = null_counts[col].item()
        if null_count > 0:
            pct = (null_count / total_rows) * 100
            cols_with_nulls.append((col, null_count, pct))

    if cols_with_nulls:
        print("Columns with missing data:")
        for col, count, pct in sorted(cols_with_nulls, key=lambda x: x[1], reverse=True):
            print(f"  - {col:30s} {count:6,} ({pct:5.1f}%)")
    else:
        print("No missing data found!")


def show_sample(df, n=5):
    """Show sample rows from the dataset."""
    print("\n" + "=" * 80)
    print(f"SAMPLE DATA (First {n} rows)")
    print("=" * 80 + "\n")

    print(df.head(n))


def explore_data(file_path):
    """Main exploration function."""
    print(f"\n{'=' * 80}")
    print(f"DATA EXPLORATION REPORT")
    print(f"{'=' * 80}")
    print(f"\nFile: {file_path}")
    print(f"File type: {detect_file_type(file_path).upper()}")

    # Read data
    try:
        df = read_data(file_path)
    except Exception as e:
        print(f"\nError reading file: {e}")
        return 1

    # Run analyses
    analyze_schema(df)
    analyze_missing_data(df)
    analyze_numeric_columns(df)
    analyze_categorical_columns(df)
    analyze_temporal_columns(df)
    show_sample(df)

    # Recommendations
    print("\n" + "=" * 80)
    print("VISUALIZATION RECOMMENDATIONS")
    print("=" * 80 + "\n")

    numeric_cols = [col for col in df.columns if df.schema[col] in [pl.Int8, pl.Int16, pl.Int32, pl.Int64, pl.Float32, pl.Float64]]
    string_cols = [col for col in df.columns if df.schema[col] == pl.Utf8]
    date_cols = [col for col in df.columns if df.schema[col] in [pl.Date, pl.Datetime]]

    if date_cols and numeric_cols:
        print("✓ Time series data detected → Consider line charts for trends")

    if string_cols and numeric_cols:
        print("✓ Categorical + numeric data → Consider bar charts for comparisons")

    if len(numeric_cols) >= 2:
        print("✓ Multiple numeric columns → Consider scatter plots for relationships")

    if numeric_cols:
        print("✓ Numeric data present → Consider histograms for distributions")

    if string_cols:
        cat_col = string_cols[0]
        unique_count = df.select(cat_col).unique().height
        if unique_count <= 10:
            print(f"✓ Few categories in '{cat_col}' → Consider pie chart for proportions")

    print("\n" + "=" * 80 + "\n")

    return 0


def main():
    if len(sys.argv) != 2:
        print("Usage: python explore_data.py <data_file>")
        print("\nSupported formats: CSV, Excel (.xlsx), Parquet, JSON")
        print("\nExamples:")
        print("  python explore_data.py data.csv")
        print("  python explore_data.py sales.xlsx")
        print("  python explore_data.py metrics.parquet")
        return 1

    file_path = sys.argv[1]

    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        return 1

    return explore_data(file_path)


if __name__ == "__main__":
    sys.exit(main())
