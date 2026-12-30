# 📊 Superstore Sales Dashboard

An interactive dashboard for exploring sales, profit and orders across the United States, built with Python, Streamlit and Plotly on the Sample Superstore dataset.

**Live demo:** [open the dashboard](https://thilani-sales-dashboard.streamlit.app/)

## Features

- **Five KPI cards:** total sales, total profit, orders, profit margin and average order value
- **Sidebar filters:** order date range, region, segment, category and sub-category
- **Search:** find records by product or customer name
- **Clear filters:** reset the filters with one click
- **Profile card:** shows the viewer's name and initials
- **Download:** export the filtered records as a CSV file
- **Custom design:** dark theme with an animated title

## Visualisations

| Chart | Type | Question it answers |
|---|---|---|
| Monthly sales and profit | Line chart | How do sales and profit change over time? |
| Sales by segment | Donut chart | Which customer segment buys the most? |
| Sales by region and category | Grouped bar chart | How do categories compare across regions? |
| Profit by sub-category | Horizontal bar chart | Which sub-categories make or lose money? |
| Sales by state | Choropleth map | Where do sales come from? |
| Top products | Funnel chart | Which eight products sell the most? |
| Discount vs profit | Scatter plot | How does profit vary with discount? |
| Profit spread by category | Box plot | How widely does profit vary, and where are the outliers? |

## Headline figures

For the full dataset (January 2014 to December 2017):

| Measure | Value |
|---|---|
| Total sales | $2,297,201 |
| Total profit | $286,397 |
| Orders | 5,009 |
| Profit margin | 12.5% |
| Average order value | $459 |

## Data cleaning

The app cleans the data when it loads:

1. Removes spaces around column names and key text values
2. Removes rows that contain nothing except a Row ID
3. Removes duplicate rows
4. Converts dates and numeric columns to the correct types
5. Drops rows that are missing values the dashboard needs
6. Adds state codes for the map

## Technologies

- Python
- Streamlit
- pandas
- NumPy
- Plotly Express
- HTML and CSS

## Project structure

```
superstore-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── Sample - Superstore.csv
└── images/
    └── dashboard.png
```

## Getting started

You need Python 3 and Git installed.

1. Clone the repository:

   ```bash
   git clone https://github.com/ThilaniDilmani/superstore-dashboard.git
   cd superstore-dashboard
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS or Linux
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the app:

   ```bash
   streamlit run app.py
   ```

5. Open `http://localhost:8501` in your browser.

## How to use

1. Type your name in the sidebar and press Enter.
2. Choose a date range and any filters. The cards, charts and tables update together.
3. Hover over a chart to see exact values.
4. Scroll to **Data** to view records and summary statistics, or download the filtered CSV.

## Author

**Thilani Dilmani Senarath**
Final-year BSc (Hons) Data Science undergraduate, SLTC Research University

- [GitHub](https://github.com/ThilaniDilmani)
