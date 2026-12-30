"""Superstore Sales Dashboard. Run with: streamlit run app.py"""
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

APP_DIR = Path(__file__).parent
DATA_FILES = ["data/superstore.csv", "data/Sample - Superstore.csv",
              "superstore.csv", "Sample - Superstore.csv"]
COLORS = ["#22D3EE", "#C471F5", "#FF8A3D", "#34D399"]
FILTER_COLUMNS = ["Region", "Segment", "Category", "Sub-Category"]
STATES = dict(zip(
    "Alabama,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming".split(","),
    "AL AZ AR CA CO CT DE DC FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
))

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital@1&display=swap');
.stApp {background:#0B1A3A;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stSidebar"] {background:#BFDBFE;}
[data-testid="stSidebar"] :is(h1,h2,h3,p,label) {color:#0B1A3A;}
[data-testid="stSidebar"] :is([data-baseweb="select"]>div,[data-baseweb="input"],input) {background:#13264F;color:#fff;}
[data-testid="stSidebar"] button p {color:#fff;}
.stApp [data-testid="stMain"] :is(h1,h2,h3,h1 span,h2 span,h3 span,[data-baseweb="tab"] p) {color:#fff;}
[class*="st-key-panel"] {background:#13264F;border-radius:16px;padding:1rem;}

.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1rem;margin-bottom:1.5rem;}
.card {border-radius:16px;padding:1.1rem 1.3rem;color:#fff;}
.card b {display:block;font-size:2rem;line-height:1.3;}

.banner {background:linear-gradient(110deg,#6D28D9,#EA9D9D 55%,#EA9D9D);border-radius:20px;
         padding:1.6rem 2rem;margin-bottom:1.2rem;box-shadow:0 10px 30px rgba(34,211,238,.25);
         text-align:center;}
.banner .title {color:#601D49;font-family:Georgia,serif;font-size:2.5rem;font-weight:400;line-height:1.4;}
.banner .subtitle {color:#2E0B23;margin-top:.3rem;font-family:'Playfair Display',serif;font-style:italic;}
.word {display:inline-block;white-space:nowrap;margin:0 .15em;}
.letter {display:inline-block;animation:fly-in 1s ease-out both;}
.c0 {--x:-50vw;--y:-40vh;}
.c1 {--x:50vw;--y:-40vh;}
.c2 {--x:-50vw;--y:40vh;}
.c3 {--x:50vw;--y:40vh;}
@keyframes fly-in {
  from {opacity:0;transform:translate(var(--x),var(--y)) rotate(360deg);}
  to   {opacity:1;transform:translate(0,0) rotate(0);}
}
.profile {text-align:center;border-radius:20px;padding:1.4rem 1rem 1rem;margin-bottom:1rem;
          background:linear-gradient(160deg,#6D28D9,#2563EB 55%,#0891B2);box-shadow:0 8px 20px rgba(11,26,58,.3);}
.avatar {width:76px;height:76px;margin:0 auto .7rem;border-radius:50%;background:#13264F;color:#fff;
         border:4px solid transparent;background:linear-gradient(#13264F,#13264F) padding-box,
         linear-gradient(135deg,#22D3EE,#C471F5,#FF8A3D) border-box;
         display:flex;align-items:center;justify-content:center;font-size:1.8rem;font-weight:700;}
.profile-name {color:#fff;font-size:1.2rem;font-weight:700;overflow-wrap:anywhere;}
.profile-role {color:#E0F2FE;font-size:.85rem;}
</style>
"""


# Data cleaning: remove unusable rows and fix data types.
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove unusable rows and fix data types."""
    df = df.copy()
    df.columns = df.columns.str.strip()

    # Remove rows that contain nothing except Row ID
    df = df.dropna(how="all", subset=df.columns.drop("Row ID", errors="ignore"))
    df = df.drop_duplicates()

    # Remove extra spaces from text columns only
    for column in ["Order ID", "Customer Name", "Segment", "State", "Region",
                   "Category", "Sub-Category", "Product Name"]:
        df[column] = df[column].str.strip()

    # Invalid dates and numbers become missing values
    for column in ["Order Date", "Ship Date"]:
        df[column] = pd.to_datetime(df[column], format="mixed", errors="coerce")
    for column in ["Sales", "Quantity", "Discount", "Profit"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Drop rows missing values the dashboard needs
    df = df.dropna(subset=["Order ID", "Order Date", "Customer Name", "Segment",
                           "State", "Region", "Category", "Sub-Category",
                           "Product Name", "Sales", "Quantity", "Discount", "Profit"])
    return df.reset_index(drop=True)


# Cache the data so it is not reloaded on every redraw.
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = clean_data(pd.read_csv(path, encoding="latin1"))
    df["State Code"] = df["State"].map(STATES)
    return df


# Title animation: each letter gets its own delay.
def flying_text(text: str) -> str:
    """Wrap each letter in a span so it can be animated."""
    words, i = [], 0
    for word in text.split():
        letters = ""
        for ch in word:
            letters += f'<span class="letter c{i % 4}" style="animation-delay:{i * 0.05:.2f}s">{ch}</span>'
            i += 1
        words.append(f'<span class="word">{letters}</span>')
    return " ".join(words)


# Sidebar profile card with initials and name.
def show_profile() -> None:
    """Show a profile card above the box where the name is typed."""
    card = st.sidebar.empty()
    name = st.sidebar.text_input("Your name", key="username", placeholder="Type and press Enter").strip()
    initials = "".join(word[0] for word in name.split()[:2]).upper() or "👤"
    card.markdown(
        f'<div class="profile"><div class="avatar">{escape(initials)}</div>'
        f'<div class="profile-name">{escape(name or "Guest")}</div>'
        '<div class="profile-role">Dashboard viewer</div></div>',
        unsafe_allow_html=True)


# Reset every sidebar control.
def clear_filters(first, last) -> None:
    """Reset every sidebar control. Runs before the page is redrawn."""
    st.session_state["dates"] = (first, last)
    st.session_state["search"] = ""
    for column in FILTER_COLUMNS:
        st.session_state[column] = []


# Sidebar controls for filtering the data.
def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Draw the sidebar controls and return the matching rows."""
    st.sidebar.header("Filters")
    first, last = df["Order Date"].min().date(), df["Order Date"].max().date()
    st.session_state.setdefault("dates", (first, last))
    dates = st.sidebar.date_input("Order date range", min_value=first, max_value=last, key="dates")
    if not dates:
        dates = (first, last)
    start, end = dates if len(dates) == 2 else (dates[0], last)
    mask = df["Order Date"].between(pd.Timestamp(start), pd.Timestamp(end))

    for column in FILTER_COLUMNS:
        # Sub-category choices follow the filters above it.
        options = sorted(df.loc[mask, column].unique())
        chosen = st.sidebar.multiselect(column, options, placeholder="All", key=column)
        if chosen:
            mask &= df[column].isin(chosen)

    query = st.sidebar.text_input("Search product or customer", key="search").strip()
    if query:
        mask &= (df["Product Name"].str.contains(query, case=False, regex=False)
                 | df["Customer Name"].str.contains(query, case=False, regex=False))
    st.sidebar.button("Clear filters", on_click=clear_filters, args=(first, last),
                      type="primary", width="stretch")
    return df[mask]


# KPI cards at the top of the page.
def show_kpis(df: pd.DataFrame) -> None:
    sales, profit = df["Sales"].sum(), df["Profit"].sum()
    orders = df["Order ID"].nunique()
    margin = profit / sales if sales else 0
    average = sales / orders if orders else 0
    cards = [
        ("Total sales", f"${sales:,.0f}", "#E00000,#AA5E7A"),
        ("Total profit", f"${profit:,.0f}", "#0FB5C9,#2F80ED"),
        ("Orders", f"{orders:,}", "#FF9F2E,#F4623A"),
        ("Profit margin", f"{margin:.1%}", "#22B07D,#0E8C8C"),
        ("Average order value", f"${average:,.0f}", "#F4568C,#C0398F"),
    ]
    html = "".join(
        f'<div class="card" style="background:linear-gradient(135deg,{c})">{label}<b>{value}</b></div>'
        for label, value, c in cards
    )
    st.markdown(f'<div class="cards">{html}</div>', unsafe_allow_html=True)


# Show a Plotly chart inside a titled panel.
def panel(column, key: str, title: str, fig) -> None:
    """Place a Plotly figure inside a titled panel."""
    fig.update_layout(height=340, margin=dict(l=50, r=10, t=10, b=40), legend_title_text="",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#fff")
    fig.update_xaxes(automargin=True, gridcolor="#334B7D")
    fig.update_yaxes(automargin=True, gridcolor="#334B7D")
    with column.container(key=f"panel_{key}"):
        st.subheader(title)
        st.plotly_chart(fig, width="stretch", theme=None)


def show_charts(df: pd.DataFrame) -> None:
    monthly = df.resample("MS", on="Order Date")[["Sales", "Profit"]].sum().reset_index()
    left, right = st.columns([3, 2])
    trend = px.line(monthly, x="Order Date", y=["Sales", "Profit"], markers=True,
                    color_discrete_map={"Sales": "#4ADD82", "Profit": "#FFF449"})
    panel(left, "trend", "Monthly sales and profit", trend)
    panel(right, "segment", "Sales by segment",
          px.pie(df, names="Segment", values="Sales", hole=0.55, color="Segment",
                 color_discrete_map={"Consumer": "#E9A6A6",
                                     "Corporate": "#864879",
                                     "Home Office": "#3F3351"}))
# Show two bar charts side by side: sales by region and category, profit by sub-category.
    left, right = st.columns(2)
    by_region = df.groupby(["Region", "Category"], as_index=False)["Sales"].sum()
    bars = px.bar(by_region, x="Region", y="Sales", color="Category", barmode="group",
                  color_discrete_map={"Furniture": "#00F7FF", "Office Supplies": "#FF0087",
                                      "Technology": "#5D0E41"})
    panel(left, "region", "Sales by region and category", bars)
    by_sub = df.groupby("Sub-Category", as_index=False)["Profit"].sum().sort_values("Profit")
    by_sub["Result"] = np.where(by_sub["Profit"] >= 0, "Profit", "Loss")
    panel(right, "sub", "Profit by sub-category",
          px.bar(by_sub, x="Profit", y="Sub-Category", color="Result", orientation="h",
                 color_discrete_map={"Profit": "#FFBE98", "Loss": "#6FB3E0"},
                 category_orders={"Sub-Category": by_sub["Sub-Category"].tolist()[::-1]}))

# Show a choropleth map of sales by state and a funnel chart of top products.
    left, right = st.columns([3, 2])
    by_state = df.groupby(["State", "State Code"], as_index=False)["Sales"].sum()
    fig = px.choropleth(by_state, locations="State Code", locationmode="USA-states", scope="usa",
                        color="Sales", hover_name="State", color_continuous_scale="Tealgrn")
    fig.update_geos(bgcolor="rgba(0,0,0,0)", lakecolor="#13264F")
    panel(left, "map", "Sales by state", fig)
    top = df.groupby("Product Name", as_index=False)["Sales"].sum().nlargest(8, "Sales")
    names = top["Product Name"].tolist()
    funnel = px.funnel(top, x="Sales", y="Product Name", color_discrete_sequence=["#DC0083"])
    funnel.update_traces(texttemplate="$%{value:,.0f}", textposition="inside")

    # Shorten only the axis labels, so hovering still shows the full name.
    funnel.update_yaxes(title="", tickvals=names,
                        ticktext=[n if len(n) <= 28 else n[:28] + "…" for n in names])
    panel(right, "top", "Top products", funnel)

    category_colors = {"Furniture": "#DAB716", "Office Supplies": "#FF671A",
                       "Technology": "#FA3518"}
    left, right = st.columns(2)
    panel(left, "discount", "Discount vs profit",
          px.scatter(df, x="Discount", y="Profit", color="Category",
                     color_discrete_map=category_colors, opacity=0.6))
    panel(right, "box", "Profit spread by category",
          px.box(df, x="Category", y="Profit", color="Category",
                 color_discrete_map=category_colors))

# Show the filtered records and summary statistics in tabs.
def show_tables(df: pd.DataFrame) -> None:
    st.subheader("Data")
    records, stats = st.tabs(["Filtered records", "Summary statistics"])
    with records:
        st.dataframe(df.drop(columns="State Code"), hide_index=True, width="stretch")
        st.download_button("Download filtered CSV", df.to_csv(index=False),
                           "filtered_sales.csv", "text/csv")
    with stats:
        st.dataframe(df[["Sales", "Quantity", "Discount", "Profit"]].describe(), width="stretch")

# Main function: set up the page and call the other functions.
def main() -> None:
    st.set_page_config(page_title="Superstore dashboard", page_icon="📊", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        f'<div class="banner"><div class="title">{flying_text("📊 Superstore Sales Dashboard")}</div>'
        '<div class="subtitle">Explore sales, profit and orders across the United States</div></div>',
        unsafe_allow_html=True)
    path = next((APP_DIR / name for name in DATA_FILES if (APP_DIR / name).exists()), None)
    if path is None:
        st.error(f"Dataset not found. Put superstore.csv in {APP_DIR / 'data'}")
        st.stop()
    show_profile()
    df = sidebar_filters(load_data(path))
    if df.empty:
        st.warning("No records match. Widen the date range or remove a filter.")
        st.stop()
    show_kpis(df)
    show_charts(df)
    show_tables(df)


if __name__ == "__main__":
    main()






