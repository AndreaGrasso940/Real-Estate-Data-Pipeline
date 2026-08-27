import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# setup app
st.set_page_config(page_title="Data Engineering Portfolio", layout="wide")
st.title("Real Estate Investment - Data Pipeline & Analysis")

# load data and setup in-memory db
@st.cache_data # cache for performance
def load_data():
    df = pd.read_excel("Output finale prep step 4.xlsx")
    df['Bedrooms'] = df['HOUSE_TYPE'].str.extract(r'(\d+)BR').astype(float)
    df['ANNUAL_AIRBNB_RENT'] = df['PRICE_PER_NIGHT'] * 365 * df['Occupancy Rate']
    return df

df = load_data()
conn = sqlite3.connect(':memory:', check_same_thread=False)
df.to_sql('portfolio_data', conn, index=False, if_exists='replace')

# tab layout
tab1, tab2 = st.tabs(["SQL Playground & Business Insights", "Interactive Dashboard"])

# tab 1: sql area
with tab1:
    st.header("Data Exploration and Business Logic")
    st.markdown("Use this console to query the database in real-time or explore the strategic queries prepared for the investment team.")

    # business insights section
    st.subheader("Top 3 Business Queries")

    with st.expander("1. Margin Analysis: Which cities have the best Revenue/Fixed Costs ratio?"):
        st.markdown("**Business Goal:** Identify cities where the impact of local taxes and service costs erodes gross revenue the least. A high ratio indicates safer margins.")
        st.code("""
SELECT City,
       ROUND(AVG(ANNUAL_AIRBNB_RENT), 2) AS Avg_Revenue,
       ROUND(AVG(LOCAL_ANNUAL_TAXES + AIRBNB_SERVICE_COST), 2) AS Avg_Fixed_Costs,
       ROUND(AVG(ANNUAL_AIRBNB_RENT) / AVG(LOCAL_ANNUAL_TAXES + AIRBNB_SERVICE_COST), 2) AS Profitability_Ratio
FROM portfolio_data
GROUP BY City
HAVING Avg_Revenue > 15000
ORDER BY Profitability_Ratio DESC
LIMIT 5;
        """, language="sql")

    with st.expander("2. Strategic Comparison: Which houses are more profitable on Airbnb vs traditional rent?"):
        st.markdown("**Business Goal:** Guide purchases towards property types (e.g., 2-bedroom vs 4-bedroom) that maximize the ROI gap between the tourist and residential markets.")
        st.code("""
SELECT HOUSE_TYPE,
       COUNT(*) AS Property_Count,
       ROUND(AVG(AIRBNB_YROI) * 100, 2) AS Avg_Airbnb_ROI_Pct,
       ROUND(AVG(RENT_YROI) * 100, 2) AS Avg_Traditional_ROI_Pct
FROM portfolio_data
GROUP BY HOUSE_TYPE
HAVING Property_Count > 10
ORDER BY Avg_Airbnb_ROI_Pct DESC
LIMIT 5;
        """, language="sql")

    with st.expander("3. Market 'Sweet Spot': Low acquisition cost but high occupancy"):
        st.markdown("**Business Goal:** Find golden opportunities. Properties requiring a low initial investment (CapEx < 150k) but guaranteeing an occupancy rate above 50%.")
        st.code("""
SELECT City,
       HOUSE_TYPE,
       HOUSE_PRICE,
       ROUND(`Occupancy Rate` * 100, 2) AS Occupancy_Pct,
       ROUND(ANNUAL_AIRBNB_RENT, 2) AS Expected_Annual_Revenue
FROM portfolio_data
WHERE HOUSE_PRICE <= 150000
  AND `Occupancy Rate` >= 0.50
ORDER BY Expected_Annual_Revenue DESC
LIMIT 5;
        """, language="sql")

    st.markdown("---")

    # interactive sql area
    st.subheader("SQL Console")
    default_query = """SELECT City, HOUSE_TYPE, HOUSE_PRICE, Bedrooms
FROM portfolio_data
WHERE Bedrooms % 2 = 0
LIMIT 10;"""
    user_query = st.text_area("Copy one of the queries above or write your own:", value=default_query, height=150)

    if st.button("Execute Query"):
        try:
            result_df = pd.read_sql_query(user_query, conn)
            st.success(f"Query executed successfully! ({len(result_df)} rows returned)")
            st.dataframe(result_df, width='stretch')
        except Exception as e:
            st.error(f"SQL Error: {e}")

# tab 2: interactive dashboard
with tab2:
    st.header("Investment Simulation (What-If Analysis)")

    # summary and goal
    st.markdown("""
    **Simulation Goal:** This interactive tool allows management to dynamically evaluate the net profitability of Sicilian properties (coastal cities, even-numbered bedrooms constraint).
    By modifying the underlying financial parameters (Equity, Leverage, and Rates), the algorithm automatically filters out unsustainable options and recalculates operational cash flows (OpEx) in real-time, avoiding debt double-counting.
    """)
    st.markdown("---")

    # input parameters
    col1, col2, col3 = st.columns(3)
    equity = col1.number_input("Equity (€)", min_value=0, value=200000, step=10000)
    loan_amount = col2.number_input("Loan Amount (€)", min_value=0, value=150000, step=10000)
    interest_rate = col3.slider("Annual Interest Rate (%)", min_value=1.0, max_value=10.0, value=2.6, step=0.1)

    # budget and payment calculation
    budget_totale = equity + loan_amount
    annual_loan_payment = (loan_amount * (1 + (interest_rate/100 * 5))) / 5

    st.info(f"**Total Available Budget (Max CapEx):** €{budget_totale:,.2f} | **Annual Loan Payment (OpEx):** €{annual_loan_payment:,.2f}")

    # dynamic query for top 10
    sea_cities = ('Favignana', 'San Vito Lo Capo', 'Taormina', 'Cefalù', 'Lipari', 'Siracusa', 'Palermo', 'Catania')

    query_dynamic = f"""
    SELECT
        City || ' - ' || HOUSE_TYPE AS Property_ID,
        City,
        HOUSE_PRICE,
        (ANNUAL_AIRBNB_RENT - ({annual_loan_payment} + LOCAL_ANNUAL_TAXES + AIRBNB_SERVICE_COST)) AS Net_Annual_Profit
    FROM portfolio_data
    WHERE Bedrooms % 2 = 0
      AND City IN {sea_cities}
      AND HOUSE_PRICE <= {budget_totale}
    ORDER BY Net_Annual_Profit DESC
    LIMIT 10;
    """

    df_dynamic = pd.read_sql_query(query_dynamic, conn)

    if df_dynamic.empty:
        st.warning("No houses meet the criteria with this budget. Try increasing equity or loan amount!")
    else:
        # bar chart
        fig = px.bar(
            df_dynamic,
            x='Net_Annual_Profit',
            y='Property_ID',
            orientation='h',
            title='Top 10 Recommended Investments by Net Profitability',
            labels={'Net_Annual_Profit': 'Net Annual Profit (€)', 'Property_ID': 'Property'},
            text_auto='.2s'
        )

        # solid colorblind-friendly green
        fig.update_traces(marker_color='#1b9e77', textposition="outside")
        fig.update_layout(yaxis={'categoryorder':'total ascending'}, height=500)

        st.plotly_chart(fig, width='stretch')
        st.dataframe(df_dynamic, width='stretch')
