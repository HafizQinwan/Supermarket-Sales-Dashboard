import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Page settings
st.set_page_config(page_title="Supermarket Sales Dashboard", layout="wide")

# Find CSV file automatically
base = Path(__file__).resolve().parent

possible_files = [
   base / "data" / "SuperMarket Analysis.csv",
    base / "Supermarket Analysis.csv",
    base.parent / "data" / "Supermarket Analysis.csv"
]

csv_file = next((p for p in possible_files if p.exists()), None)

st.title("Supermarket Sales Dashboard")
st.write("Explore supermarket sales, products, customers and payments.")

if csv_file is None:
    st.error("CSV file nahi mili. Supermarket Analysis.csv ko data folder mein rakhein.")
    st.stop()

# Load data
df = pd.read_csv(csv_file)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

if st.sidebar.button("Reset Filters"):
    for key in ["city_filter", "product_filter", "sales_filter", "search_filter", "date_filter"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

cities = sorted(df["City"].dropna().unique())
selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities,
    key="city_filter"
)

products = sorted(df["Product line"].dropna().unique())
selected_product = st.sidebar.selectbox(
    "Select Product",
    ["All"] + products,
    key="product_filter"
)

min_sales = float(df["Sales"].min())
max_sales = float(df["Sales"].max())

sales_range = st.sidebar.slider(
    "Sales Range",
    min_value=min_sales,
    max_value=max_sales,
    value=(min_sales, max_sales),
    key="sales_filter"
)

search_text = st.sidebar.text_input(
    "Search",
    placeholder="Search invoice, city or product...",
    key="search_filter"
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    key="date_filter"
)

# Apply filters
filtered = df.copy()

filtered = filtered[filtered["City"].isin(selected_cities)]
filtered = filtered[
    (filtered["Sales"] >= sales_range[0]) &
    (filtered["Sales"] <= sales_range[1])
]

if selected_product != "All":
    filtered = filtered[filtered["Product line"] == selected_product]

if search_text:
    search_columns = ["Invoice ID", "City", "Product line", "Customer type"]
    mask = filtered[search_columns].astype(str).apply(
        lambda col: col.str.contains(search_text, case=False, na=False)
    ).any(axis=1)
    filtered = filtered[mask]

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered["Date"].dt.date >= start_date) &
        (filtered["Date"].dt.date <= end_date)
    ]

if filtered.empty:
    st.warning("In filters ke mutabiq koi data nahi mila. Filters change karein.")
    st.stop()

# KPI cards
st.subheader("Sales Overview")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${filtered['Sales'].sum():,.2f}")
col2.metric("Total Invoices", f"{filtered['Invoice ID'].nunique():,}")
col3.metric("Average Rating", f"{filtered['Rating'].mean():.2f} / 10")
col4.metric("Total Quantity", f"{filtered['Quantity'].sum():,}")

st.divider()

sns.set_theme(style="whitegrid")

# Prepare chart data
daily_sales = filtered.groupby("Date")["Sales"].sum().sort_index()
product_sales = filtered.groupby("Product line")["Sales"].sum().sort_values(ascending=False)

st.subheader("Sales Charts")

# Chart 1: Pie Chart
st.markdown("### 1. Sales Share by Product Line")
fig, ax = plt.subplots(figsize=(7, 5))
pie_data = filtered.groupby("Product line")["Sales"].sum()
ax.pie(pie_data, labels=pie_data.index, autopct="%1.1f%%", startangle=90)
ax.set_title("Sales Share by Product Line")
st.pyplot(fig)
plt.close(fig)

# Chart 2: Histogram
st.markdown("### 2. Sales Distribution")
fig, ax = plt.subplots(figsize=(8, 4))
sns.histplot(data=filtered, x="Sales", bins=20, kde=True, ax=ax)
ax.set_title("Distribution of Sales")
ax.set_xlabel("Sales Amount")
ax.set_ylabel("Number of Transactions")
st.pyplot(fig)
plt.close(fig)

# Chart 3: Line Chart
st.markdown("### 3. Daily Sales Trend")
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(daily_sales.index, daily_sales.values, marker="o")
ax.set_title("Daily Sales Trend")
ax.set_xlabel("Date")
ax.set_ylabel("Total Sales")
plt.xticks(rotation=45)
st.pyplot(fig)
plt.close(fig)

# Chart 4: Bar Chart
st.markdown("### 4. Sales by Product Line")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(x=product_sales.values, y=product_sales.index, ax=ax)
ax.set_title("Total Sales by Product Line")
ax.set_xlabel("Total Sales")
ax.set_ylabel("Product Line")
st.pyplot(fig)
plt.close(fig)

# Chart 5: Scatter Plot
st.markdown("### 5. Unit Price vs Sales")
fig, ax = plt.subplots(figsize=(8, 4))
sns.scatterplot(data=filtered, x="Unit price", y="Sales", hue="Gender", ax=ax)
ax.set_title("Unit Price vs Sales")
ax.set_xlabel("Unit Price")
ax.set_ylabel("Sales")
st.pyplot(fig)
plt.close(fig)

# Chart 6: Box Plot
st.markdown("### 6. Sales by Gender")
fig, ax = plt.subplots(figsize=(8, 4))
sns.boxplot(data=filtered, x="Gender", y="Sales", ax=ax)
ax.set_title("Sales Distribution by Gender")
ax.set_xlabel("Gender")
ax.set_ylabel("Sales")
st.pyplot(fig)
plt.close(fig)

# Chart 7: Heatmap
st.markdown("### 7. Numeric Data Heatmap")
fig, ax = plt.subplots(figsize=(9, 6))
numeric_data = filtered.select_dtypes(include="number")
sns.heatmap(numeric_data.corr(), annot=True, cmap="coolwarm", fmt=".2f", ax=ax)
ax.set_title("Correlation Heatmap")
st.pyplot(fig)
plt.close(fig)

# Chart 8: Area Chart
st.markdown("### 8. Daily Sales Area Chart")
fig, ax = plt.subplots(figsize=(9, 4))
ax.fill_between(daily_sales.index, daily_sales.values, alpha=0.4)
ax.plot(daily_sales.index, daily_sales.values)
ax.set_title("Daily Sales Area Chart")
ax.set_xlabel("Date")
ax.set_ylabel("Sales")
plt.xticks(rotation=45)
st.pyplot(fig)
plt.close(fig)

# Chart 9: Count Plot
st.markdown("### 9. Transactions by Product Line")
fig, ax = plt.subplots(figsize=(8, 4))
sns.countplot(data=filtered, y="Product line", ax=ax)
ax.set_title("Number of Transactions by Product Line")
ax.set_xlabel("Number of Transactions")
ax.set_ylabel("Product Line")
st.pyplot(fig)
plt.close(fig)

# Chart 10: Violin Plot
st.markdown("### 10. Customer Rating by Product Line")
fig, ax = plt.subplots(figsize=(10, 5))
sns.violinplot(data=filtered, x="Product line", y="Rating", ax=ax)
ax.set_title("Customer Rating by Product Line")
ax.set_xlabel("Product Line")
ax.set_ylabel("Rating")
plt.xticks(rotation=25)
st.pyplot(fig)
plt.close(fig)

# Data table
st.subheader("Filtered Sales Data")
st.write(f"Showing {len(filtered)} records")
st.dataframe(filtered, use_container_width=True)

st.caption("Dataset: Kaggle - Supermarket Sales")
