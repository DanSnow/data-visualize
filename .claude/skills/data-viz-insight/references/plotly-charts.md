# Plotly Chart Selection Guide

Complete reference for creating interactive visualizations with Plotly Graph Objects.

**IMPORTANT:** Always use Plotly Graph Objects (`plotly.graph_objects`) instead of Plotly Express. Graph Objects provides more control, doesn't require numpy, and works better with Polars DataFrames.

## Quick Start: Graph Objects Essentials

### Why Graph Objects over Express?
1. **No numpy dependency** - Works without additional dependencies
2. **Better Polars integration** - Use `.to_list()` for explicit data conversion
3. **More control** - Fine-grained customization of every chart element
4. **Better performance** - Direct data handling without intermediate conversions

### Key Patterns

**Data conversion from Polars:**
```python
import plotly.graph_objects as go

# Convert Polars columns to lists
x_data = df["category"].to_list()
y_data = df["value"].to_list()
```

**Basic chart structure:**
```python
fig = go.Figure(data=[
    go.Bar(x=x_data, y=y_data)  # Chart type: Bar, Scatter, Line, etc.
])
fig.update_layout(
    title="Chart Title",
    xaxis_title="X Axis Label",
    yaxis_title="Y Axis Label"
)
fig  # Return or display
```

**Color customization:**
```python
marker=dict(
    color=values,              # Color by value
    colorscale='Blues',        # Color scheme: Blues, Reds, Greens, Viridis, etc.
    showscale=False           # Hide color scale legend
)
```

## Table of Contents

- Bar Charts
- Line Charts
- Scatter Plots
- Pie Charts
- Histograms
- Box & Violin Plots
- Heatmaps
- Area Charts
- Bubble Charts
- Customization Patterns

## Bar Charts

**Use for:** Comparing categories, rankings, discrete values, group comparisons

### Simple Bar Chart
```python
import plotly.graph_objects as go

# Prepare data from Polars DataFrame
categories = df["category"].to_list()
values = df["value"].to_list()

fig = go.Figure(data=[
    go.Bar(
        x=categories,
        y=values
    )
])
fig.update_layout(
    title="Values by Category",
    xaxis_title="Category",
    yaxis_title="Value"
)
fig
```

### Horizontal Bar Chart
```python
# Better for long category names
fig = go.Figure(data=[
    go.Bar(
        y=df["category"].to_list(),
        x=df["value"].to_list(),
        orientation='h'
    )
])
fig.update_layout(
    title="Horizontal Comparison",
    xaxis_title="Value",
    yaxis_title="Category"
)
fig
```

### Grouped Bar Chart
```python
# Compare multiple series side-by-side
fig = px.bar(
    df,
    x="month",
    y="sales",
    color="region",  # Creates groups
    barmode="group",  # Options: 'group', 'stack', 'relative'
    title="Sales by Region and Month"
)
```

### Stacked Bar Chart
```python
# Show part-to-whole relationships
fig = px.bar(
    df,
    x="quarter",
    y="revenue",
    color="product",
    barmode="stack",
    title="Revenue Composition by Quarter"
)
```

### Sorted Bar Chart
```python
# Sort by value for better readability
df_sorted = df.sort_values("value", ascending=False)
fig = px.bar(
    df_sorted,
    x="category",
    y="value",
    title="Top Categories (Sorted)"
)
```

## Line Charts

**Use for:** Time series, trends over time, continuous data

### Simple Line Chart
```python
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=df["date"].to_list(),
    y=df["value"].to_list(),
    mode='lines',
    name='Value'
))
fig.update_layout(
    title="Trend Over Time",
    xaxis_title="Date",
    yaxis_title="Value"
)
fig
```

### Line with Markers
```python
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=df["date"].to_list(),
    y=df["value"].to_list(),
    mode='lines+markers',
    line=dict(color='#ff6b6b', width=3),
    marker=dict(size=8)
))
fig.update_layout(
    title="Trend Over Time",
    xaxis_title="Date",
    yaxis_title="Value",
    showlegend=False
)
fig
```

### Multiple Lines
```python
fig = px.line(
    df,
    x="date",
    y="value",
    markers=True,  # Add markers at data points
    title="Line Chart with Markers"
)
```

### Smoothed Line
```python
# Use line_shape for smooth curves
fig = px.line(
    df,
    x="x",
    y="y",
    line_shape='spline',  # Options: 'linear', 'spline', 'hv', 'vh', 'hvh', 'vhv'
    title="Smoothed Line"
)
```

## Scatter Plots

**Use for:** Relationships, correlations, distributions, outlier detection

### Basic Scatter
```python
fig = px.scatter(
    df,
    x="variable1",
    y="variable2",
    title="Relationship Between Variables"
)
```

### Colored by Category
```python
fig = px.scatter(
    df,
    x="x",
    y="y",
    color="category",  # Color points by category
    title="Scatter Plot by Category"
)
```

### Sized by Value
```python
fig = px.scatter(
    df,
    x="x",
    y="y",
    size="value",  # Size bubbles by value
    title="Bubble Chart"
)
```

### Scatter with Trendline
```python
fig = px.scatter(
    df,
    x="x",
    y="y",
    trendline="ols",  # Ordinary least squares regression line
    title="Scatter with Trendline"
)
```

### Rich Hover Information
```python
fig = px.scatter(
    df,
    x="date",
    y="price",
    color="category",
    size="quantity",
    hover_data={
        "description": True,  # Show in hover
        "id": False,         # Hide from hover
        "price": ":.2f"      # Custom formatting
    },
    title="Interactive Scatter"
)
```

## Pie Charts

**Use for:** Proportions and percentages (best with <7 categories)

### Simple Pie Chart
```python
fig = px.pie(
    df,
    values="amount",
    names="category",
    title="Distribution by Category"
)
```

### Donut Chart
```python
fig = px.pie(
    df,
    values="amount",
    names="category",
    hole=0.4,  # Creates donut chart
    title="Donut Chart"
)
```

### Pie with Percentages
```python
fig = px.pie(
    df,
    values="amount",
    names="category",
    title="Distribution (%)"
)
fig.update_traces(textinfo='percent+label')
```

### Exploded Slice
```python
# Highlight specific slices
fig = px.pie(df, values="amount", names="category")
fig.update_traces(
    pull=[0.1, 0, 0, 0],  # Pull out first slice
    marker=dict(line=dict(color='white', width=2))
)
```

## Histograms

**Use for:** Distribution of single variable, frequency analysis

### Basic Histogram
```python
fig = px.histogram(
    df,
    x="value",
    title="Value Distribution"
)
```

### Custom Bin Size
```python
fig = px.histogram(
    df,
    x="value",
    nbins=30,  # Number of bins
    title="Distribution with 30 Bins"
)
```

### Grouped Histogram
```python
# Compare distributions across categories
fig = px.histogram(
    df,
    x="value",
    color="category",
    barmode="overlay",  # Options: 'stack', 'overlay', 'group'
    opacity=0.7,
    title="Distribution Comparison"
)
```

### Cumulative Histogram
```python
fig = px.histogram(
    df,
    x="value",
    cumulative=True,
    title="Cumulative Distribution"
)
```

## Box & Violin Plots

**Use for:** Distribution with quartiles, outlier detection, comparing distributions

### Box Plot
```python
fig = px.box(
    df,
    x="category",
    y="value",
    title="Distribution by Category"
)
```

### Box Plot with Points
```python
fig = px.box(
    df,
    x="category",
    y="value",
    points="all",  # Show all points (options: 'all', 'outliers', False)
    title="Box Plot with Data Points"
)
```

### Violin Plot
```python
# Shows distribution density
fig = px.violin(
    df,
    x="category",
    y="value",
    box=True,  # Show box plot inside
    points="all",  # Show points
    title="Violin Plot"
)
```

### Horizontal Box Plot
```python
fig = px.box(
    df,
    y="category",
    x="value",
    orientation='h',
    title="Horizontal Box Plot"
)
```

## Heatmaps

**Use for:** Correlation matrices, pivot tables, density visualization

### Correlation Heatmap
```python
import plotly.graph_objects as go

# Get correlation matrix
corr_matrix = df.select(pl.col(pl.NUMERIC_DTYPES)).corr()

fig = go.Figure(data=go.Heatmap(
    z=corr_matrix.to_numpy(),
    x=corr_matrix.columns,
    y=corr_matrix.columns,
    colorscale='RdBu',
    zmid=0
))
fig.update_layout(title="Correlation Heatmap")
fig.show()
```

### Annotated Heatmap
```python
# Show values in cells
fig = go.Figure(data=go.Heatmap(
    z=matrix,
    x=x_labels,
    y=y_labels,
    text=matrix,  # Show values
    texttemplate='%{text:.2f}',
    colorscale='Viridis'
))
```

### Pivot Table Heatmap
```python
# Create pivot table first
pivot = df.group_by(["category", "month"]).agg(
    pl.col("value").sum()
).pivot(values="value", index="category", columns="month")

fig = px.imshow(
    pivot,
    title="Monthly Values by Category",
    color_continuous_scale='Blues'
)
```

## Area Charts

**Use for:** Cumulative values, filled time series, stacked compositions

### Simple Area Chart
```python
fig = px.area(
    df,
    x="date",
    y="cumulative_value",
    title="Cumulative Growth"
)
```

### Stacked Area Chart
```python
# Show composition over time
fig = px.area(
    df,
    x="date",
    y="value",
    color="category",
    title="Stacked Area Chart"
)
```

### Area with Line
```python
fig = px.area(
    df,
    x="date",
    y="value",
    line_shape='spline'
)
fig.update_traces(line=dict(width=2))
```

## Bubble Charts

**Use for:** Three-variable relationships (x, y, size)

### Basic Bubble Chart
```python
fig = px.scatter(
    df,
    x="x_value",
    y="y_value",
    size="size_value",
    color="category",
    title="Bubble Chart",
    size_max=60  # Maximum bubble size
)
```

### Animated Bubble Chart
```python
# Animate over time
fig = px.scatter(
    df,
    x="gdp_per_capita",
    y="life_expectancy",
    size="population",
    color="continent",
    animation_frame="year",  # Animate by year
    title="Animated Bubble Chart"
)
```

## Customization Patterns

### Titles and Labels
```python
fig.update_layout(
    title="Chart Title",
    title_font_size=20,
    xaxis_title="X Axis Label",
    yaxis_title="Y Axis Label",
    font=dict(family="Arial", size=12)
)
```

### Axis Formatting
```python
fig.update_xaxes(
    tickformat=".2f",  # Number format
    tickangle=-45,     # Rotate labels
    range=[0, 100]     # Set axis range
)

fig.update_yaxes(
    type="log",        # Logarithmic scale
    gridcolor='lightgray'
)
```

### Legend
```python
fig.update_layout(
    showlegend=True,
    legend=dict(
        orientation="h",  # Horizontal legend
        yanchor="bottom",
        y=-0.2,
        xanchor="center",
        x=0.5,
        title="Legend Title"
    )
)
```

### Hover Settings
```python
fig.update_layout(
    hovermode="x unified"  # Options: 'x', 'y', 'closest', 'x unified', 'y unified'
)

# Customize hover template
fig.update_traces(
    hovertemplate='<b>%{x}</b><br>Value: %{y:.2f}<extra></extra>'
)
```

### Colors
```python
# Built-in color sequences
import plotly.express as px

# Use specific color palette
fig = px.bar(
    df, x="x", y="y", color="category",
    color_discrete_sequence=px.colors.qualitative.Set3
)

# Custom color mapping
color_map = {"A": "red", "B": "blue", "C": "green"}
fig = px.bar(df, x="x", y="y", color="category", color_discrete_map=color_map)

# Continuous color scale
fig = px.scatter(
    df, x="x", y="y", color="value",
    color_continuous_scale="Viridis"  # Options: Viridis, Plasma, Blues, Reds, etc.
)
```

### Size and Margins
```python
fig.update_layout(
    width=800,
    height=600,
    margin=dict(l=50, r=50, t=80, b=50)
)
```

### Background and Grid
```python
fig.update_layout(
    plot_bgcolor='white',
    paper_bgcolor='white',
    xaxis=dict(showgrid=True, gridcolor='lightgray'),
    yaxis=dict(showgrid=True, gridcolor='lightgray')
)
```

### Annotations
```python
fig.add_annotation(
    x=5,
    y=10,
    text="Important Point",
    showarrow=True,
    arrowhead=2,
    arrowcolor="red"
)
```

### Multiple Subplots
```python
from plotly.subplots import make_subplots
import plotly.graph_objects as go

fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=("Plot 1", "Plot 2", "Plot 3", "Plot 4")
)

fig.add_trace(
    go.Scatter(x=[1, 2, 3], y=[4, 5, 6]),
    row=1, col=1
)

fig.add_trace(
    go.Bar(x=[1, 2, 3], y=[2, 3, 4]),
    row=1, col=2
)

fig.update_layout(height=600, showlegend=False)
fig.show()
```

## Interactive Features

### Range Slider
```python
fig.update_xaxes(rangeslider_visible=True)
```

### Buttons
```python
fig.update_layout(
    updatemenus=[
        dict(
            buttons=list([
                dict(label="Linear", method="relayout", args=[{"yaxis.type": "linear"}]),
                dict(label="Log", method="relayout", args=[{"yaxis.type": "log"}])
            ]),
            direction="down",
            showactive=True,
        )
    ]
)
```

### Dropdown Filters
```python
fig.update_layout(
    updatemenus=[
        dict(
            buttons=[
                dict(label="All", method="update", args=[{"visible": [True, True, True]}]),
                dict(label="Category A", method="update", args=[{"visible": [True, False, False]}]),
                dict(label="Category B", method="update", args=[{"visible": [False, True, False]}]),
            ],
            direction="down",
        )
    ]
)
```

## Common Plotly Express Functions

Quick reference:

```python
px.scatter()      # Scatter plot, bubble chart
px.line()         # Line chart
px.area()         # Area chart
px.bar()          # Bar chart
px.histogram()    # Histogram
px.box()          # Box plot
px.violin()       # Violin plot
px.pie()          # Pie chart
px.sunburst()     # Hierarchical pie chart
px.treemap()      # Treemap
px.funnel()       # Funnel chart
px.scatter_matrix()  # Scatter matrix
px.parallel_coordinates()  # Parallel coordinates
px.parallel_categories()   # Parallel categories
px.density_heatmap()      # 2D density
px.density_contour()      # Contour plot
px.imshow()       # Heatmap from matrix
```

## Best Practices

1. **Choose the right chart type** based on your data and story
2. **Use color intentionally** - not just for decoration
3. **Label clearly** - titles, axes, and legends should be self-explanatory
4. **Keep it simple** - avoid chart junk and unnecessary elements
5. **Make it interactive** - leverage Plotly's hover, zoom, and filter features
6. **Consider your audience** - adjust complexity and detail appropriately
7. **Test responsiveness** - ensure charts work at different screen sizes
8. **Use consistent styling** - maintain visual coherence across charts
