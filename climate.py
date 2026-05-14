import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


st.set_page_config(page_title="Climate Change Dashboard", layout="wide")
@st.cache_data
def load_data():
    df = pd.read_csv('climate_change_dataset.csv')
    return df

df = load_data()


st.sidebar.header("Filter Dashboard")

year_list = sorted(df['Year'].unique())
selected_years = st.sidebar.slider("Select Year Range", 
                                   min_value=int(min(year_list)), 
                                   max_value=int(max(year_list)), 
                                   value=(int(min(year_list)), int(max(year_list))))


country_list = ["All"] + sorted(df['Country'].unique().tolist())
selected_country = st.sidebar.selectbox("Select Country", country_list)


filtered_df = df[(df['Year'] >= selected_years[0]) & (df['Year'] <= selected_years[1])]
if selected_country != "All":
    filtered_df = filtered_df[filtered_df['Country'] == selected_country]


st.title("🌍 Climate Change Global Insights")
st.markdown(f"Currently showing data for: **{selected_country}** from **{selected_years[0]} to {selected_years[1]}**")


m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Temp", f"{filtered_df['Avg Temperature (°C)'].mean():.2f} °C")
m2.metric("Total CO2 (Billion Tons)", f"{filtered_df['Total CO2 Emissions (Tons)'].sum() / 1e9:.2f}B")
m3.metric("Avg Forest Cover", f"{filtered_df['Forest Area %'].mean():.1f}%")
m4.metric("Extreme Events", int(filtered_df['Extreme Weather Events'].sum()))

st.divider()


col1, col2 = st.columns(2)

with col1:
    st.subheader("Top 10 CO2 Emitting Countries")
    
    top_co2 = filtered_df.groupby('Country')['Total CO2 Emissions (Tons)'].sum().nlargest(10).reset_index()
    fig_bar = px.bar(top_co2, x='Total CO2 Emissions (Tons)', y='Country', 
                     orientation='h', color='Total CO2 Emissions (Tons)',
                     color_continuous_scale='Reds', template='plotly_dark')
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    st.subheader("Temperature Classification Distribution")
   
    temp_dist = filtered_df['Temperature Classification'].value_counts().reset_index()
    fig_donut = px.pie(temp_dist, values='count', names='Temperature Classification', 
                       hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel,
                       template='plotly_dark')
    st.plotly_chart(fig_donut, use_container_width=True)

st.subheader("Temperature Trends Over Time")

temp_trend = filtered_df.groupby('Year')['Avg Temperature (°C)'].mean().reset_index()
fig_line = px.line(temp_trend, x='Year', y='Avg Temperature (°C)', 
                   markers=True, line_shape='spline', render_mode='svg',
                   template='plotly_dark')
st.plotly_chart(fig_line, use_container_width=True)


st.subheader("CO2 Emissions vs. Temperature")
fig_scatter = px.scatter(filtered_df, x='CO2 Emissions (Tons/Capita)', y='Avg Temperature (°C)',
                         color='Country', size='Population', hover_name='Country',
                         log_x=True, size_max=60, template='plotly_dark')
st.plotly_chart(fig_scatter, use_container_width=True)



c1, c2 = st.columns(2)

with c1:
    st.subheader("🔗 Variable Correlation")
    
    corr = filtered_df[['Avg Temperature (°C)', 'CO2 Emissions (Tons/Capita)', 
                        'Sea Level Rise (mm)', 'Rainfall (mm)', 'Forest Area %']].corr()
    fig_heatmap = px.imshow(corr, text_auto=True, aspect="auto", 
                             color_continuous_scale='RdBu_r', template='plotly_dark')
    st.plotly_chart(fig_heatmap, use_container_width=True)

with c2:
    st.subheader("📦 Temperature Distribution (Outliers)")
  
    fig_box = px.box(filtered_df, x="Country", y="Avg Temperature (°C)", 
                     color="Country", template='plotly_dark')
    st.plotly_chart(fig_box, use_container_width=True)

st.subheader("⏳ CO2 vs Temperature Over Time (Animated)")

fig_anim = px.scatter(df, x="CO2 Emissions (Tons/Capita)", y="Avg Temperature (°C)", 
                      animation_frame="Year", animation_group="Country",
                      size="Population", color="Country", hover_name="Country",
                      log_x=True, size_max=55, range_x=[1, 50], range_y=[0, 45],
                      template='plotly_dark')
st.plotly_chart(fig_anim, use_container_width=True)
