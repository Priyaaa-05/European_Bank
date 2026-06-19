import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load Data
@st.cache_data
def load_data():
    # Make sure 'European_Bank.csv' is uploaded to your Colab files
    df = pd.read_csv('European_Bank.csv')
    return df

df = load_data()

st.title("🏦 Bank Customer Retention Dashboard")
st.markdown("Interactive metrics and insights for churn mitigation strategies.")

# ----------------------------------------------------
# USER CAPABILITIES (Sidebar Inputs)
# ----------------------------------------------------
st.sidebar.header("🎛️ Filter Capabilities")

# Geography filter
countries = df['geography'].unique()
selected_countries = st.sidebar.multiselect("Select Countries", countries, default=list(countries))

# Product Count Slider
min_prod, max_prod = int(df['numofproducts'].min()), int(df['numofproducts'].max())
selected_products = st.sidebar.slider("Number of Products", min_prod, max_prod, (min_prod, max_prod))

# Balance and Salary Thresholds
max_balance = float(df['balance'].max())
max_salary = float(df['estimatedsalary'].max())

balance_threshold = st.sidebar.slider("Minimum Balance Threshold", 0.0, max_balance, 0.0)
salary_threshold = st.sidebar.slider("Minimum Salary Threshold", 0.0, max_salary, 0.0)

# Apply Sidebar Filters to Data
filtered_df = df[
    (df['geography'].isin(selected_countries)) &
    (df['numofproducts'].between(selected_products[0], selected_products[1])) &
    (df['balance'] >= balance_threshold) &
    (df['estimatedsalary'] >= salary_threshold)
]

# ----------------------------------------------------
# CORE MODULES (Main Dashboard)
# ----------------------------------------------------

# Module 1: Engagement vs Churn Overview
st.header("🔹 Module 1: Engagement vs Churn Overview")
if not filtered_df.empty:
    churn_rate = filtered_df['exited'].mean() * 100
    st.metric(label="Current Churn Rate", value=f"{churn_rate:.2f}%")
    
    fig1, ax1 = plt.subplots(figsize=(6, 3.5))
    sns.countplot(data=filtered_df, x='isactivemember', hue='exited', ax=ax1, palette='Set2')
    ax1.set_title("Churn by Active Membership")
    ax1.set_xticklabels(['Inactive', 'Active'])
    st.pyplot(fig1)
else:
    st.warning("No data matches the selected filters.")

st.write("---")

# Module 2: Product Utilization Impact Analysis
st.header("🔹 Module 2: Product Utilization Impact")
if not filtered_df.empty:
    prod_churn = filtered_df.groupby('numofproducts')['exited'].mean() * 100
    
    fig2, ax2 = plt.subplots(figsize=(6, 3.5))
    sns.barplot(x=prod_churn.index, y=prod_churn.values, ax=ax2, palette='Blues_r')
    ax2.set_ylabel("Churn Rate (%)")
    ax2.set_xlabel("Number of Products")
    ax2.set_title("Churn Rate vs Number of Products")
    st.pyplot(fig2)

st.write("---")

# Module 3: High-Value Disengaged Customer Detector
st.header("🔹 Module 3: High-Value Disengaged Customer Detector")
st.markdown("Lists inactive customers holding high asset values based on your thresholds:")

high_value_at_risk = filtered_df[
    (filtered_df['isactivemember'] == 0) & 
    ((filtered_df['balance'] > df['balance'].median()) | (filtered_df['estimatedsalary'] > df['estimatedsalary'].median()))
]

st.dataframe(high_value_at_risk[['customerid', 'surname', 'geography', 'balance', 'estimatedsalary', 'exited']])

st.write("---")

# Module 4: Retention Strength Scoring Panels
st.header("🔹 Module 4: Retention Strength Score")
if not filtered_df.empty:
    # A simple score: active members with 2 products get higher scores, high product counts get penalties
    active_ratio = filtered_df['isactivemember'].mean()
    ideal_product_ratio = filtered_df['numofproducts'].isin([1, 2]).mean()
    
    retention_score = int((active_ratio * 50) + (ideal_product_ratio * 50))
    
    st.subheader(f"Current Segment Retention Score: *{retention_score} / 100*")
    if retention_score > 70:
        st.success("🟢 Safe Zone: This segment exhibits strong loyalty metrics.")
    elif retention_score > 40:
        st.warning("🟡 Caution Zone: Moderate churn risk observed. Consider active engagement campaigns.")
    else:
        st.error("🔴 High Churn Risk: This segment needs immediate relationship interventions.")