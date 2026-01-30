import streamlit as st
import pandas as pd
import geopandas as gpd
import plotly.express as px

st.set_page_config(page_title="Silver Analytics Dashboard", layout="wide")

st.title("Silver Price Calculator")

unit = st.radio("Select Weight Unit", ["Grams", "Kilograms"])
weight = st.number_input("Enter Weight", min_value=0.0)
price_per_gram = st.number_input("Current Silver Price (INR per gram)", min_value=0.0)

weight_in_grams = weight * 1000 if unit == "Kilograms" else weight
total_cost_inr = weight_in_grams * price_per_gram

st.subheader(f"Total Cost: ₹ {total_cost_inr:,.2f}")

st.header("Currency Conversion")
conversion_rate = st.number_input("INR to USD Rate", value=92.0)
total_cost_usd = total_cost_inr / conversion_rate if conversion_rate > 0 else 0
st.write(f"Total Cost in USD: ${total_cost_usd:,.2f}")

st.header("Historical Silver Price Trend")

price_data = pd.read_csv("historical_silver_price.csv")
price_data['Month'] = pd.to_datetime(price_data['Month'], format='%b').dt.month
price_data['Date'] = pd.to_datetime(dict(year=price_data['Year'], month=price_data['Month'], day=1))
price_data = price_data.sort_values("Date")

filter_option = st.selectbox("Filter by Price Range (INR/kg)", [
    "≤ 20,000",
    "20,000 - 30,000",
    "≥ 30,000"
])

if filter_option == "≤ 20,000":
    filtered = price_data[price_data['Silver_Price_INR_per_kg'] <= 20000]
elif filter_option == "20,000 - 30,000":
    filtered = price_data[
        (price_data['Silver_Price_INR_per_kg'] > 20000) &
        (price_data['Silver_Price_INR_per_kg'] <= 30000)
    ]
else:
    filtered = price_data[price_data['Silver_Price_INR_per_kg'] >= 30000]

fig_price = px.line(
    filtered,
    x='Date',
    y='Silver_Price_INR_per_kg',
    title="Historical Silver Price Trend",
    labels={"Silver_Price_INR_per_kg": "Price (INR/kg)", "Date": "Year"},
    line_shape='spline',
    markers=True
)
fig_price.update_traces(line=dict(color='purple', width=3), marker=dict(size=6))
fig_price.update_layout(plot_bgcolor='white', xaxis=dict(showgrid=True, gridcolor='lightgrey'),
                        yaxis=dict(showgrid=True, gridcolor='lightgrey'))
st.plotly_chart(fig_price, use_container_width=True)

st.title("Silver Sales Dashboard - India")

india_map = gpd.read_file("india_st.shp")
sales_data = pd.read_csv("state_wise_silver_purchased_kg.csv")
india_map["STATE"] = india_map["STATE"].str.strip().str.title()
sales_data["State"] = sales_data["State"].str.strip().str.title()

sales_data["State"] = sales_data["State"].replace({
    "Uttaranchal": "Uttaranchal",
    "Chhattisgarh": "Chhattisgarh",
    "Telengana": "Telangana",
    "Ladakh": "Ladakh",
    "Jharkhand": "Jharkhand",
    "Jammu & Kashmir": "Jammu And Kashmir",
    "Odisha": "Orissa",
    "Andaman And Nicobar Islands": "Andaman & Nicobar",
    "Dadra And Nagar Haveli And Daman And Diu": "Dadra And Nagar Haveli"
})

merged = india_map.merge(
    sales_data, 
    left_on="STATE", 
    right_on="State", 
    how="left"
)
merged["Silver_Purchased_kg"] = pd.to_numeric(
    merged["Silver_Purchased_kg"], errors="coerce"
).fillna(0)
geojson_data = merged.__geo_interface__

fig_map = px.choropleth(
    merged,
    geojson=geojson_data,
    locations="STATE",
    featureidkey="properties.STATE",
    color="Silver_Purchased_kg",
    hover_name="STATE",
    color_continuous_scale=px.colors.sequential.PuRd,
)
fig_map.update_geos(fitbounds="locations", visible=False)
fig_map.update_layout(title_text="State-wise Silver Purchases in India", title_x=0.5)
st.plotly_chart(fig_map, use_container_width=True)

st.subheader("Top 5 Silver Purchasing States")
top5 = sales_data.sort_values(by="Silver_Purchased_kg", ascending=False).head(5)
fig_bar = px.bar(
    top5, 
    x="State", 
    y="Silver_Purchased_kg",
    text_auto=True,
    color="Silver_Purchased_kg",
    color_continuous_scale=px.colors.sequential.PuRd,
    labels={"Silver_Purchased_kg": "Purchases (kg)", "State": "State"}
)
fig_bar.update_layout(title_text="Top 5 States by Silver Purchases", title_x=0.5,
                      plot_bgcolor='white', xaxis=dict(showgrid=False),
                      yaxis=dict(showgrid=True, gridcolor='lightgrey'))
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("January Silver Price Trend Over Years")
jan_data = price_data[price_data['Date'].dt.month == 1]
fig_jan = px.line(
    jan_data,
    x="Year",
    y="Silver_Price_INR_per_kg",
    markers=True,
    line_shape='spline',
    color_discrete_sequence=['purple'],
    labels={"Silver_Price_INR_per_kg": "Price (INR/kg)", "Year": "Year"},
    title="January Silver Price Trend"
)
fig_jan.update_layout(plot_bgcolor='white', xaxis=dict(showgrid=True, gridcolor='lightgrey'),
                       yaxis=dict(showgrid=True, gridcolor='lightgrey'))
st.plotly_chart(fig_jan, use_container_width=True)