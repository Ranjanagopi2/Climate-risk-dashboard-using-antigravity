import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
import numpy as np

# Apply custom CSS
def load_css():
    st.markdown("""
        <style>
            .reportview-container {
                background: #f8f9fa;
            }
            h1, h2, h3 {
                font-family: 'Inter', sans-serif;
                color: #2c3e50;
            }
            .metric-card {
                background: white;
                padding: 1.5rem;
                border-radius: 8px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                margin-bottom: 1rem;
            }
            .metric-value {
                font-size: 2rem;
                font-weight: 700;
                color: #e74c3c;
            }
            .metric-label {
                font-size: 0.9rem;
                color: #7f8c8d;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            .risk-high {
                color: #c0392b;
                font-weight: 600;
            }
            .risk-medium {
                color: #d35400;
                font-weight: 600;
            }
        </style>
    """, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="Climate Risk Dashboard", page_icon="🌍", layout="wide")
    load_css()

    st.title("Climate Risk & Trend Interpretation Dashboard")
    st.markdown("An executive overview of long-term temperature trends, volatility, and forward-looking risks.")

    # Sidebar configuration
    st.sidebar.header("Data Source & Settings")
    uploaded_file = st.sidebar.file_uploader("Upload Climate Data (CSV)", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        st.sidebar.info("Using built-in sample data. Upload a full CSV to override.")
        try:
            df = pd.read_csv("sample_data.csv")
        except:
            st.error("Sample data not found. Please upload a CSV file.")
            return

    # Data prep
    if 'dt' in df.columns:
        df['dt'] = pd.to_datetime(df['dt'])
        df['Year'] = df['dt'].dt.year
        
        # We need a metric to track. Assuming 'LandAverageTemperature' exists.
        if 'LandAverageTemperature' in df.columns:
            target_col = 'LandAverageTemperature'
            unc_col = 'LandAverageTemperatureUncertainty'
            
            # Annual aggregation
            annual_df = df.groupby('Year').agg({target_col: 'mean', unc_col: 'mean'}).reset_index()
            annual_df = annual_df.dropna()

            # --- EXECUTIVE SUMMARY ---
            st.markdown("---")
            st.header("Executive Summary")
            
            col1, col2, col3 = st.columns(3)
            
            latest_year = annual_df['Year'].max()
            first_year = annual_df['Year'].min()
            
            # Compute decade averages
            recent_decade = annual_df[annual_df['Year'] > latest_year - 10][target_col].mean()
            first_decade = annual_df[annual_df['Year'] <= first_year + 10][target_col].mean()
            warming_diff = recent_decade - first_decade
            
            with col1:
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-label">Observed Warming ({first_year} to {latest_year})</div>
                    <div class="metric-value">+{warming_diff:.2f} °C</div>
                </div>
                ''', unsafe_allow_html=True)
            with col2:
                highest_temp = annual_df[target_col].max()
                h_year = annual_df.loc[annual_df[target_col].idxmax(), 'Year']
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-label">Warmest Year on Record</div>
                    <div class="metric-value">{h_year} ({highest_temp:.2f} °C)</div>
                </div>
                ''', unsafe_allow_html=True)
            with col3:
                volatility = annual_df[target_col].std()
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-label">Temperature Volatility (Std Dev)</div>
                    <div class="metric-value">{volatility:.2f} °C</div>
                </div>
                ''', unsafe_allow_html=True)

            # --- VISUALIZATIONS ---
            st.markdown("---")
            st.header("Long-Term Temperature Trends")
            
            rolling_window = st.sidebar.slider("Trend Smoothing (Years)", min_value=1, max_value=30, value=10)
            annual_df['Rolling_Mean'] = annual_df[target_col].rolling(window=rolling_window).mean()

            fig = go.Figure()

            # Uncertainty band
            if unc_col in annual_df.columns:
                upper_bound = annual_df[target_col] + annual_df[unc_col]
                lower_bound = annual_df[target_col] - annual_df[unc_col]
                
                fig.add_trace(go.Scatter(
                    x=annual_df['Year'].tolist() + annual_df['Year'].tolist()[::-1],
                    y=upper_bound.tolist() + lower_bound.tolist()[::-1],
                    fill='toself',
                    fillcolor='rgba(231, 76, 60, 0.2)',
                    line=dict(color='rgba(255,255,255,0)'),
                    hoverinfo="skip",
                    showlegend=False,
                    name='Uncertainty'
                ))

            # Annual points
            fig.add_trace(go.Scatter(
                x=annual_df['Year'], 
                y=annual_df[target_col],
                mode='markers',
                marker=dict(color='rgba(149, 165, 166, 0.5)', size=6),
                name='Annual Average'
            ))

            # Trend line
            fig.add_trace(go.Scatter(
                x=annual_df['Year'], 
                y=annual_df['Rolling_Mean'],
                mode='lines',
                line=dict(color='#c0392b', width=3),
                name=f'{rolling_window}-Year Trend'
            ))

            fig.update_layout(
                title=f"Global Land Average Temperature ({first_year}-{latest_year})",
                xaxis_title="Year",
                yaxis_title="Temperature (°C)",
                template="plotly_white",
                height=500,
                hovermode="x unified"
            )
            st.plotly_chart(fig, use_container_width=True)

            # --- PROJECTIONS ---
            st.markdown("---")
            st.header("Forward-Looking Risk Projections")
            
            proj_years = st.sidebar.slider("Forecast Horizon (Years)", min_value=10, max_value=100, value=50)
            
            # Simple Linear model for demo
            X = annual_df['Year'].values.reshape(-1, 1)
            y = annual_df[target_col].values
            model = LinearRegression().fit(X, y)
            
            future_years = np.array(range(latest_year + 1, latest_year + proj_years + 1)).reshape(-1,1)
            predictions = model.predict(future_years)
            
            # Plot projection
            proj_fig = go.Figure()
            proj_fig.add_trace(go.Scatter(
                x=annual_df['Year'], 
                y=annual_df[target_col],
                mode='lines', marker=dict(color='#34495e'), name='Historical Data'
            ))
            proj_fig.add_trace(go.Scatter(
                x=future_years.flatten(), 
                y=predictions,
                mode='lines', line=dict(color='#e67e22', dash='dash', width=3), name='Linear Projection'
            ))
            
            proj_fig.update_layout(
                title=f"Temperature Projection to {latest_year + proj_years}",
                xaxis_title="Year",
                yaxis_title="Projected Temp (°C)",
                template="plotly_white",
                height=400
            )
            st.plotly_chart(proj_fig, use_container_width=True)
            
            # Risk Interpretation
            st.subheader("Risk Interpretation")
            base_temp = annual_df.iloc[:30][target_col].mean() # pre-industrial baseline roughly
            proj_end_temp = predictions[-1]
            diff_from_base = proj_end_temp - base_temp
            
            risk_level = "HIGH" if diff_from_base > 2.0 else ("MEDIUM" if diff_from_base > 1.5 else "LOW")
            risk_class = "risk-high" if risk_level == "HIGH" else "risk-medium"

            risk_markdown = f"""
            Based on the current trajectory, the temperature is projected to reach **{proj_end_temp:.2f} °C** by {latest_year + proj_years}.
            This represents an increase of **{diff_from_base:.2f} °C** compared to the early historical baseline.
            
            Systemic Risk Level: <span class="{risk_class}">{risk_level}</span>
            
            **Implications for Policymakers:**
            - **Infrastructure:** Extreme heat events are significantly more likely. Cooling systems and grid capacities require resilience upgrades.
            - **Agriculture:** Shifting growing seasons and potential drought risk affecting crop yields.
            - **Health:** Increased morbidity associated with prolonged heatwaves in vulnerable populations.
            """
            
            st.info("The projections above utilize a linear extension intended for high-level risk communication. Advanced econometric or climate models (e.g. CMIP6) should be employed for exact prescriptive planning.")
            st.markdown(risk_markdown, unsafe_allow_html=True)
            
        else:
            st.error("Dataset must contain 'LandAverageTemperature'.")
    else:
        st.error("Dataset must contain 'dt' column.")

if __name__ == "__main__":
    main()
