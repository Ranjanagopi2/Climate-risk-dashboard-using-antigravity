# Climate Risk & Trend Interpretation Dashboard 🌍

## Context
Climate datasets are vast, but communities, governments, and executives often struggle to convert raw csv numbers into localized, actionable understanding of systemic risk and long-term change. 

This project provides a clean, executive-ready **Streamlit dashboard** designed to instantly translate complex historical climate observations into clear trend visualizations, forward-looking projections, and plain-English risk interpretations.

## Features
- **Data Ingestion:** Upload any standard formatted climate dataset (requires a date column and temperature column). Includes built-in sample data for immediate testing.
- **Executive Summary:** Instantly computes high-level metrics like Total Observed Warming and Temperature Volatility (standard deviation).
- **Long-Term Trend Visualization:** Interactive Plotly charts that allow users to adjust **Trend Smoothing** via a slider to filter out annual noise and observe the true underlying trajectory, complete with uncertainty bands (margin of error).
- **Forward-Looking Projections:** Implements a linear forecasting model letting users set a **Forecast Horizon** (10 to 100 years into the future) to see where temperatures are heading based on historical momentum.
- **Dynamic Risk Interpretation:** Automatically assesses the projected temperature against historical baselines to generate a Systemic Risk Level (LOW, MEDIUM, HIGH) accompanied by actionable policy implications for infrastructure, agriculture, and health.

## Target Audience
This tool bridges the gap between data science and public policy. It is built for:
- Policymakers & Government Officials
- Urban Planners & Civil Engineers
- Sustainability Officers & Analysts
- Risk Managers & Actuaries

## Installation & Setup

### Prerequisites
- Python 3.8 or higher.

### 1. Clone the repository
```bash
git clone https://github.com/your-username/climate-risk-dashboard.git
cd climate-risk-dashboard
2. Install dependencies
It is recommended to use a virtual environment.
```bash
pip install -r requirements.txt
3. Run the application
```bash
streamlit run app.py
The application will automatically open in your default browser at http://localhost:8501.

### Usage
Open the dashboard in your browser.
The app will load with standard 
sample_data.csv
 out of the box.
Use the left sidebar to upload a new CSV. The CSV must contain dt (Date) and LandAverageTemperature columns to function.
Adjust the Trend Smoothing and Forecast Horizon sliders in the sidebar to see the visualizations and Risk Interpretation text update in real-time.

### Tech Stack
Framework: Streamlit
Data Manipulation: Pandas, NumPy
Machine Learning (Forecasting): Scikit-Learn (LinearRegression)
Data Visualization: Plotly Express / Graph Objects
