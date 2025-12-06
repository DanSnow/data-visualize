# Polars Data Exploration Patterns

Complete reference for data exploration, manipulation, and analysis using Polars.

## Table of Contents

- Reading Data (CSV, Excel, Parquet, JSON)
- Schema Inspection
- Data Profiling
- Filtering & Transformations
- Grouping & Aggregation
- Date/Time Operations
- Common Financial Data Patterns
- Data Quality Checks

## Reading Data

### CSV Files
```python
import polars as pl

# Basic CSV reading
df = pl.read_csv("data.csv")

# With options
df = pl.read_csv(
    "data.csv",
    separator=",",
    has_header=True,
    skip_rows=0,
    n_rows=None,  # Read all rows
    encoding="utf8"
)

# Specify column types
df = pl.read_csv(
    "data.csv",
    dtypes={"amount": pl.Float64, "date": pl.Utf8}
)
```

### Excel Files
```python
# Read first sheet
df = pl.read_excel("data.xlsx")

# Specify sheet
df = pl.read_excel("data.xlsx", sheet_name="Sheet1")

# Specify sheet by index
df = pl.read_excel("data.xlsx", sheet_id=0)
```

### Parquet Files
```python
# Parquet is optimized for analytical queries
df = pl.read_parquet("data.parquet")

# Read specific columns only (column pruning)
df = pl.read_parquet("data.parquet", columns=["date", "amount"])
```

### JSON Files
```python
# JSON lines format (newline-delimited JSON)
df = pl.read_json("data.json")

# Regular JSON array
df = pl.read_json("data.json")
```

## Schema Inspection

### View Column Information
```python
# Get schema (column names and types)
schema = df.schema
# Returns: OrderedDict([('col1', DataType), ('col2', DataType), ...])

# Get column names only
columns = df.columns
# Returns: ['col1', 'col2', 'col3']

# Get data types only
dtypes = df.dtypes
# Returns: [DataType1, DataType2, DataType3]

# Column-specific type
col_type = df.schema["amount"]
# Returns: Float64
```

### Get Shape
```python
# Number of rows
rows = df.height

# Number of columns
cols = df.width

# Both at once
shape = (df.height, df.width)
print(f"Shape: {rows} rows × {cols} columns")
```

### Detailed Description
```python
# Statistical summary for all columns
df.describe()

# Summary for numeric columns only
df.select(pl.col(pl.NUMERIC_DTYPES)).describe()
```

## Data Profiling

### Summary Statistics
```python
# For numeric columns
numeric_summary = df.select(pl.col(pl.NUMERIC_DTYPES)).describe()

# Custom aggregations
df.select([
    pl.col("amount").min().alias("min_amount"),
    pl.col("amount").max().alias("max_amount"),
    pl.col("amount").mean().alias("avg_amount"),
    pl.col("amount").median().alias("median_amount"),
    pl.col("amount").std().alias("std_amount")
])
```

### Categorical Analysis
```python
# Unique value count
unique_count = df.select("category").unique().height

# Value counts using pl.len() (preferred over deprecated pl.count())
value_counts = df.group_by("category").agg(
    pl.len().alias("count")
)

# Sorted value counts
value_counts = (
    df.group_by("category")
    .agg(pl.len().alias("count"))
    .sort("count", descending=True)
)

# Top N categories
top_categories = (
    df.group_by("category")
    .agg(pl.len().alias("count"))
    .sort("count", descending=True)
    .head(10)
)
```

**Note:** `pl.count()` is deprecated as of Polars 0.20.5. Use `pl.len()` instead to count rows in a group.

### Missing Data Analysis
```python
# Null count per column
null_counts = df.null_count()

# Percentage of nulls per column
total_rows = df.height
null_pct = df.null_count().with_columns(
    [(pl.col(c) / total_rows * 100).alias(c) for c in df.columns]
)

# Columns with any nulls
cols_with_nulls = [col for col in df.columns if df[col].null_count() > 0]
```

### Sampling
```python
# First N rows
df.head(10)

# Last N rows
df.tail(10)

# Random sample
df.sample(n=100)  # Sample 100 rows
df.sample(fraction=0.1)  # Sample 10% of rows
```

## Filtering & Transformations

### Filtering Rows
```python
# Single condition
expenses = df.filter(pl.col("amount") < 0)

# Multiple conditions with AND
recent_expenses = df.filter(
    (pl.col("amount") < 0) &
    (pl.col("date") > "2025-12-01")
)

# Multiple conditions with OR
food_or_shopping = df.filter(
    (pl.col("category") == "飲食") |
    (pl.col("category") == "購物")
)

# IS NOT NULL
non_null = df.filter(pl.col("notes").is_not_null())

# String contains
cash_txns = df.filter(pl.col("source_name").str.contains("零用金"))

# In list
categories = ["飲食", "購物", "生活"]
filtered = df.filter(pl.col("category").is_in(categories))
```

### Selecting Columns
```python
# Select specific columns
subset = df.select(["date", "amount", "category"])

# Select by data type
numeric_cols = df.select(pl.col(pl.NUMERIC_DTYPES))
string_cols = df.select(pl.col(pl.Utf8))

# Select with regex
date_cols = df.select(pl.col("^.*date$"))

# Exclude columns
df_no_id = df.select(pl.exclude(["user_id", "group_id"]))
```

### Sorting
```python
# Sort by single column
sorted_df = df.sort("date")

# Sort descending
sorted_df = df.sort("date", descending=True)

# Sort by multiple columns
sorted_df = df.sort(["category", "amount"], descending=[False, True])
```

### Adding/Modifying Columns
```python
# Add new column
df = df.with_columns(
    pl.col("amount").abs().alias("abs_amount")
)

# Multiple new columns
df = df.with_columns([
    pl.col("amount").abs().alias("abs_amount"),
    (pl.col("amount") * -1).alias("negated_amount")
])

# Conditional column
df = df.with_columns(
    pl.when(pl.col("amount") < 0)
    .then(pl.lit("expense"))
    .otherwise(pl.lit("income"))
    .alias("type")
)
```

## Grouping & Aggregation

### Basic Grouping
```python
# Group by single column
category_totals = df.group_by("category").agg(
    pl.col("amount").sum().alias("total")
)

# Group by multiple columns
monthly_category = df.group_by(["year", "month", "category"]).agg(
    pl.col("amount").sum().alias("total")
)
```

### Multiple Aggregations
```python
summary = df.group_by("category").agg([
    pl.col("amount").sum().alias("total"),
    pl.col("amount").mean().alias("average"),
    pl.len().alias("count"),  # Use pl.len() instead of pl.count()
    pl.col("amount").min().alias("min"),
    pl.col("amount").max().alias("max")
])
```

### Aggregation Functions
```python
df.group_by("category").agg([
    pl.col("amount").sum(),      # Sum
    pl.col("amount").mean(),     # Average
    pl.col("amount").median(),   # Median
    pl.col("amount").std(),      # Standard deviation
    pl.col("amount").var(),      # Variance
    pl.col("amount").min(),      # Minimum
    pl.col("amount").max(),      # Maximum
    pl.len(),                    # Row count (use instead of deprecated pl.count())
    pl.col("amount").n_unique(), # Unique count
    pl.col("amount").first(),    # First value
    pl.col("amount").last()      # Last value
])
```

## Date/Time Operations

### Parsing Dates
```python
# Parse string to date
df = df.with_columns(
    pl.col("date").str.strptime(pl.Date, "%Y-%m-%d").alias("date_parsed")
)

# Parse datetime with timezone
df = df.with_columns(
    pl.col("created_at").str.strptime(
        pl.Datetime,
        "%Y-%m-%dT%H:%M:%S%z"
    )
)
```

### Extracting Date Components
```python
# Extract year, month, day
df = df.with_columns([
    pl.col("date").dt.year().alias("year"),
    pl.col("date").dt.month().alias("month"),
    pl.col("date").dt.day().alias("day"),
    pl.col("date").dt.weekday().alias("weekday"),  # 1=Mon, 7=Sun
    pl.col("date").dt.week().alias("week_of_year")
])

# Extract time components from datetime
df = df.with_columns([
    pl.col("created_at").dt.hour().alias("hour"),
    pl.col("created_at").dt.minute().alias("minute"),
    pl.col("created_at").dt.second().alias("second")
])
```

### Date Filtering
```python
# After specific date
recent = df.filter(pl.col("date") > pl.date(2025, 12, 1))

# Date range
date_range = df.filter(
    (pl.col("date") >= pl.date(2025, 11, 1)) &
    (pl.col("date") < pl.date(2025, 12, 1))
)

# Current month
import datetime
current_month = datetime.date.today().month
this_month = df.filter(pl.col("date").dt.month() == current_month)
```

### Date Arithmetic
```python
# Add days
df = df.with_columns(
    (pl.col("date") + pl.duration(days=7)).alias("week_later")
)

# Difference between dates
df = df.with_columns(
    (pl.col("payment_date") - pl.col("due_date")).alias("days_diff")
)
```

## Common Financial Data Patterns

### Absolute Values
```python
# Convert negative amounts to positive
df = df.with_columns(
    pl.col("amount").abs().alias("abs_amount")
)
```

### Running Totals
```python
# Cumulative sum (ensure sorted by date first)
df = df.sort("date").with_columns(
    pl.col("amount").cum_sum().alias("cumulative_total")
)

# Cumulative sum by category
df = df.sort("date").with_columns(
    pl.col("amount").cum_sum().over("category").alias("category_cumulative")
)
```

### Percentage Calculations
```python
# Percentage of total
total_amount = df.select(pl.col("amount").sum()).item()
df = df.with_columns(
    (pl.col("amount") / total_amount * 100).alias("percentage_of_total")
)

# Percentage by category
df = df.with_columns(
    (pl.col("amount") / pl.col("amount").sum().over("category") * 100)
    .alias("pct_within_category")
)
```

### Expense vs Income Separation
```python
# Separate expenses and income
expenses = df.filter(pl.col("amount") < 0)
income = df.filter(pl.col("amount") >= 0)

# Flag column
df = df.with_columns(
    pl.when(pl.col("amount") < 0)
    .then(pl.lit("expense"))
    .when(pl.col("amount") > 0)
    .then(pl.lit("income"))
    .otherwise(pl.lit("zero"))
    .alias("transaction_type")
)
```

### Moving Averages
```python
# 7-day moving average
df = df.sort("date").with_columns(
    pl.col("amount")
    .rolling_mean(window_size=7)
    .alias("7day_avg")
)

# Moving average by category
df = df.sort("date").with_columns(
    pl.col("amount")
    .rolling_mean(window_size=7)
    .over("category")
    .alias("category_7day_avg")
)
```

### Ranking
```python
# Rank transactions by amount
df = df.with_columns(
    pl.col("amount").rank(descending=True).alias("rank")
)

# Top N by category
top_by_category = df.with_columns(
    pl.col("amount").rank(descending=True).over("category").alias("rank_in_category")
).filter(pl.col("rank_in_category") <= 10)
```

## Data Quality Checks

### Duplicate Detection
```python
# Check for duplicate rows
duplicates = df.is_duplicated()
duplicate_count = duplicates.sum()

# Remove duplicates
df_unique = df.unique()

# Duplicates based on specific columns
df_unique = df.unique(subset=["date", "amount", "description"])
```

### Outlier Detection
```python
# Using IQR method
Q1 = df.select(pl.col("amount").quantile(0.25)).item()
Q3 = df.select(pl.col("amount").quantile(0.75)).item()
IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = df.filter(
    (pl.col("amount") < lower_bound) |
    (pl.col("amount") > upper_bound)
)
```

### Consistency Checks
```python
# Check for unexpected values
invalid_amounts = df.filter(pl.col("amount") == 0)

# Check for missing required fields
missing_category = df.filter(pl.col("category").is_null())

# Check date consistency
invalid_dates = df.filter(pl.col("payment_date") < pl.col("due_date"))
```

## Performance Tips

1. **Use lazy evaluation when possible**:
```python
# Lazy execution
lazy_df = pl.scan_csv("large_file.csv")
result = lazy_df.filter(pl.col("amount") < 0).collect()
```

2. **Column pruning**: Read only needed columns
```python
df = pl.read_csv("data.csv", columns=["date", "amount", "category"])
```

3. **Predicate pushdown**: Filter early in the pipeline
```python
# Good: Filter first
df.filter(pl.col("amount") < 0).group_by("category").agg(pl.sum("amount"))

# Less optimal: Filter after aggregation
df.group_by("category").agg(pl.sum("amount")).filter(pl.col("amount") < 0)
```

4. **Use native Polars operations instead of apply**:
```python
# Slower: Using apply
df.with_columns(
    pl.col("amount").apply(lambda x: abs(x)).alias("abs_amount")
)

# Faster: Native operation
df.with_columns(
    pl.col("amount").abs().alias("abs_amount")
)
```
