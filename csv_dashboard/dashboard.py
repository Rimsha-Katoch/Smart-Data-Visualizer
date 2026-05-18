import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from io import BytesIO
import chardet

st.set_page_config(page_title="📊 Filterable Dashboard", layout="wide")
st.title("📊 Smart Data Dashboard with Filters and Downloads")

# File uploader
uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file:
    try:
        # Detect encoding
        raw_data = uploaded_file.read()
        encoding = chardet.detect(raw_data)['encoding']
        uploaded_file.seek(0)

        # Load file
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file, encoding=encoding)
        else:
            df = pd.read_excel(uploaded_file)

        st.subheader("📄 Data Preview")
        st.dataframe(df, use_container_width=True)

        # Download full data button
        csv_download = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Full Dataset (CSV)", csv_download, "filtered_data.csv", "text/csv")

        numeric_cols = df.select_dtypes(include='number').columns.tolist()
        categorical_cols = df.select_dtypes(include='object').columns.tolist()

        if len(numeric_cols) >= 2:
            # Sidebar filters
            st.sidebar.header("🔍 Filters")

            # Category filter
            if categorical_cols:
                cat_col = st.sidebar.selectbox("Filter by Category Column", categorical_cols)
                selected_vals = st.sidebar.multiselect(f"Select {cat_col} values", df[cat_col].dropna().unique())
                if selected_vals:
                    df = df[df[cat_col].isin(selected_vals)]

            # Numeric range filter
            num_filter_col = st.sidebar.selectbox("Select Numeric Column for Range Filter", numeric_cols)
            min_val, max_val = float(df[num_filter_col].min()), float(df[num_filter_col].max())
            selected_range = st.sidebar.slider("Value Range", min_val, max_val, (min_val, max_val))
            df = df[(df[num_filter_col] >= selected_range[0]) & (df[num_filter_col] <= selected_range[1])]

            # Tabs
            tab1, tab2, tab3 = st.tabs(["📈 Charts", "📊 Statistics", "📋 Raw Data"])

            with tab1:
                st.markdown("### Select Columns for Charting")
                col1, col2 = st.columns(2)
                with col1:
                    x_col = st.selectbox("X-axis", numeric_cols)
                with col2:
                    y_col = st.selectbox("Y-axis", numeric_cols, index=1 if len(numeric_cols) > 1 else 0)

                # Charts layout
                chart1, chart2 = st.columns(2)

                with chart1:
                    st.markdown("#### 📊 Bar Chart")
                    fig1, ax = plt.subplots()
                    sns.barplot(x=x_col, y=y_col, data=df, ax=ax)
                    st.pyplot(fig1)

                    # Download chart as image
                    img_buffer = BytesIO()
                    fig1.savefig(img_buffer, format='png')
                    st.download_button("🖼️ Download Bar Chart (PNG)", img_buffer.getvalue(), "bar_chart.png", "image/png")

                with chart2:
                    st.markdown("#### 📉 Line Chart")
                    fig2 = px.line(df, x=x_col, y=y_col)
                    st.plotly_chart(fig2, use_container_width=True)

                chart3, chart4 = st.columns(2)

                with chart3:
                    st.markdown("#### 🧩 Scatter Plot")
                    fig3 = px.scatter(df, x=x_col, y=y_col)
                    st.plotly_chart(fig3, use_container_width=True)

                with chart4:
                    st.markdown("#### 🥧 Pie Chart (Top 10 Values of X)")
                    top_vals = df[x_col].value_counts().nlargest(10)
                    fig4 = px.pie(names=top_vals.index, values=top_vals.values)
                    st.plotly_chart(fig4, use_container_width=True)

            with tab2:
                st.markdown("### 📊 Descriptive Statistics of Filtered Data")
                st.dataframe(df.describe(), use_container_width=True)

            with tab3:
                st.markdown("### 📋 Raw Filtered Data")
                st.dataframe(df, use_container_width=True)

        else:
            st.warning("Upload a dataset with at least 2 numeric columns to visualize.")

    except Exception as e:
        st.error(f"❌ Error reading file: {str(e)}")
