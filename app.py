import streamlit as st
import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Earthquake Analysis Dashboard",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Global Earthquake Analysis Dashboard")
st.write("Analyze global earthquake data using MySQL and Streamlit.")


# ==========================================
# 2. CONNECT TO MYSQL
# ==========================================

@st.cache_resource
def get_connection():

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username="root",
        password="Root@123456",
        host="127.0.0.1",
        port=3306,
        database="earthquake_db"
    )

    return create_engine(connection_url)


engine = get_connection()


# ==========================================
# 3. SQL QUERIES
# ==========================================

queries = {

    "1. Total Earthquake Records": """
        SELECT COUNT(*) AS total_earthquakes
        FROM earthquakes;
    """,

    "2. Top 10 Strongest Earthquakes": """
        SELECT *
        FROM earthquakes
        WHERE mag IS NOT NULL
        ORDER BY mag DESC
        LIMIT 10;
    """,

    "3. Top 10 Deepest Earthquakes": """
        SELECT id, time, place, mag, depth_km
        FROM earthquakes
        WHERE depth_km IS NOT NULL
        ORDER BY depth_km DESC
        LIMIT 10;
    """,

    "4. Shallow Earthquakes (Depth < 50 km and Mag > 7.5)": """
        SELECT id, time, place, mag, magType, depth_km
        FROM earthquakes
        WHERE depth_km < 50 AND mag > 7.5
        ORDER BY mag DESC;
    """,

    "5. Average Magnitude by Magnitude Type": """
        SELECT magType,
               AVG(mag) AS average_magnitude
        FROM earthquakes
        WHERE mag IS NOT NULL
          AND magType IS NOT NULL
        GROUP BY magType
        ORDER BY average_magnitude DESC;
    """,

    "6. Year with Most Earthquakes": """
        SELECT YEAR(time) AS earthquake_year,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE time IS NOT NULL
        GROUP BY YEAR(time)
        ORDER BY total_earthquakes DESC
        LIMIT 1;
    """,

    "7. Month with Most Earthquakes": """
        SELECT MONTH(time) AS earthquake_month,
               MONTHNAME(time) AS earthquake_monthname,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE time IS NOT NULL
        GROUP BY MONTH(time), MONTHNAME(time)
        ORDER BY total_earthquakes DESC
        LIMIT 1;
    """,

    "8. Day of Week with Most Earthquakes": """
        SELECT DAYNAME(time) AS earthquake_day,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE time IS NOT NULL
        GROUP BY DAYNAME(time)
        ORDER BY total_earthquakes DESC
        LIMIT 1;
    """,

    "9. Earthquakes per Hour": """
        SELECT HOUR(time) AS earthquake_hour,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE time IS NOT NULL
        GROUP BY HOUR(time)
        ORDER BY earthquake_hour ASC;
    """,

    "10. Most Active Reporting Network": """
        SELECT net,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE net IS NOT NULL
        GROUP BY net
        ORDER BY total_earthquakes DESC
        LIMIT 1;
    """,

    "11. Top 5 Places by Earthquake Count": """
        SELECT place,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE place IS NOT NULL
        GROUP BY place
        ORDER BY total_earthquakes DESC
        LIMIT 5;
    """,

    "13. Average Magnitude by Reporting Network": """
        SELECT net,
               AVG(mag) AS average_magnitude
        FROM earthquakes
        WHERE net IS NOT NULL
          AND mag IS NOT NULL
        GROUP BY net
        ORDER BY average_magnitude DESC;
    """,

    "14. Reviewed vs Automatic Earthquakes": """
        SELECT status,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE status IS NOT NULL
        GROUP BY status
        ORDER BY total_earthquakes DESC;
    """,

    "15. Earthquakes by Event Type": """
        SELECT type,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE type IS NOT NULL
        GROUP BY type
        ORDER BY total_earthquakes DESC;
    """,

    "16. Earthquakes by Data Type": """
        SELECT types,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE types IS NOT NULL
        GROUP BY types
        ORDER BY total_earthquakes DESC;
    """,

    "18. High Station Coverage (NST > 50)": """
        SELECT id, place, nst
        FROM earthquakes
        WHERE nst > 50
        ORDER BY nst DESC;
    """,

    "19. Tsunamis per Year": """
        SELECT YEAR(time) AS earthquake_year,
               COUNT(*) AS total_tsunami
        FROM earthquakes
        WHERE tsunami = 1
          AND time IS NOT NULL
        GROUP BY YEAR(time)
        ORDER BY earthquake_year ASC;
    """,

    "20. Earthquakes by Status": """
        SELECT status,
               COUNT(*) AS alert_count
        FROM earthquakes
        WHERE status IS NOT NULL
        GROUP BY status
        ORDER BY alert_count DESC;
    """,

    "21. Top 5 Countries by Average Magnitude (Past 5 Years)": """
        SELECT SUBSTRING_INDEX(place, ', ', -1) AS country,
               AVG(mag) AS average_mag,
               COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE time >= DATE_SUB(CURDATE(), INTERVAL 5 YEAR)
          AND place IS NOT NULL
          AND mag IS NOT NULL
          AND time IS NOT NULL
        GROUP BY country
        ORDER BY average_mag DESC
        LIMIT 5;
    """,

    "22. Countries with Both Shallow and Deep Earthquakes Within the Same Month": """
    SELECT
        SUBSTRING_INDEX(place, ', ', -1) AS country,
        YEAR(time) AS earthquake_year,
        MONTH(time) AS earthquake_month,
        COUNT(CASE WHEN depth_km < 70 THEN 1 END) AS shallow_count,
        COUNT(CASE WHEN depth_km > 300 THEN 1 END) AS deep_count
    FROM earthquakes
    WHERE place IS NOT NULL
    GROUP BY
        SUBSTRING_INDEX(place, ', ', -1),
        YEAR(time),
        MONTH(time)
    HAVING shallow_count > 0
        AND deep_count > 0
    ORDER BY earthquake_year, earthquake_month;
    """,

    "23. Year-over-Year Growth Rate in Total Earthquakes Globally": """
        SELECT
            YEAR(time) AS earthquake_year,
            COUNT(*) AS total_earthquakes,
            LAG(COUNT(*)) OVER (ORDER BY YEAR(time)) AS previous_year_count,
            ROUND(
                (
                    COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY YEAR(time))
                ) * 100.0 /
                NULLIF(LAG(COUNT(*)) OVER (ORDER BY YEAR(time)), 0),
                2
            ) AS growth_rate_percentage
        FROM earthquakes
        WHERE time IS NOT NULL
        GROUP BY YEAR(time)
        ORDER BY earthquake_year;
    """,

    "24. Top 3 Seismically Active Regions by Earthquake Frequency and Average Magnitude": """
        SELECT
            place AS region,
            COUNT(*) AS earthquake_frequency,
            ROUND(AVG(mag), 2) AS average_magnitude
        FROM earthquakes
        WHERE place IS NOT NULL
            AND mag IS NOT NULL
        GROUP BY place
        ORDER BY earthquake_frequency DESC,
                average_magnitude DESC
        LIMIT 3;
    """,

    "25. Average Earthquake Depth by Country Within ±5° Latitude of the Equator": """
        SELECT
            SUBSTRING_INDEX(place, ', ', -1) AS country,
            ROUND(AVG(depth_km), 2) AS average_depth,
            COUNT(*) AS total_earthquakes
        FROM earthquakes
        WHERE latitude BETWEEN -5 AND 5
            AND depth_km IS NOT NULL
            AND place IS NOT NULL
        GROUP BY country
        ORDER BY average_depth DESC;
    """,

    "26. Country with the Highest Ratio of Shallow to Deep Earthquakes": """
        SELECT
            SUBSTRING_INDEX(place, ', ', -1) AS country,
            COUNT(CASE WHEN depth_km < 70 THEN 1 END) AS shallow_count,
            COUNT(CASE WHEN depth_km > 300 THEN 1 END) AS deep_count,
            ROUND(
                COUNT(CASE WHEN depth_km < 70 THEN 1 END) /
                NULLIF(COUNT(CASE WHEN depth_km > 300 THEN 1 END), 0),
                2
            ) AS shallow_deep_ratio
        FROM earthquakes
        WHERE place IS NOT NULL
            AND depth_km IS NOT NULL
        GROUP BY country
        HAVING deep_count > 0
        ORDER BY shallow_deep_ratio DESC
        LIMIT 1;
    """,

    "27. Average Magnitude Difference Between Earthquakes With and Without Tsunami Alerts": """
        SELECT
            ROUND(AVG(CASE WHEN tsunami = 1 THEN mag END), 2)
                AS tsunami_alert_avg_magnitude,
            ROUND(AVG(CASE WHEN tsunami = 0 THEN mag END), 2)
                AS no_tsunami_alert_avg_magnitude,
            ROUND(
                AVG(CASE WHEN tsunami = 1 THEN mag END) -
                AVG(CASE WHEN tsunami = 0 THEN mag END),
                2
            ) AS average_magnitude_difference
        FROM earthquakes
        WHERE mag IS NOT NULL;
    """,

    "28. Top 10 Earthquake Events with the Lowest Data Reliability": """
        SELECT
            id,
            place,
            gap,
            rms
        FROM earthquakes
        WHERE gap IS NOT NULL
            AND rms IS NOT NULL
        ORDER BY gap DESC, rms DESC
        LIMIT 10;
    """,

    "30. Top 10 Regions with the Highest Frequency of Deep-Focus Earthquakes": """
        SELECT
            place AS region,
            COUNT(*) AS deep_earthquake_frequency
        FROM earthquakes
        WHERE depth_km > 300
            AND place IS NOT NULL
        GROUP BY region
        ORDER BY deep_earthquake_frequency DESC
        LIMIT 10;
    """,
}


# ==========================================
# 4. SIDEBAR MENU
# ==========================================

st.sidebar.title("📊 Analysis Menu")

selected_query = st.sidebar.selectbox(
    "Select an analysis",
    list(queries.keys())
)


# ==========================================
# 5. EXECUTE SELECTED QUERY
# ==========================================

st.header(selected_query)

try:

    df = pd.read_sql(
        text(queries[selected_query]),
        engine
    )

    if df.empty:

        st.warning("No records found.")

    else:

        # ==========================================
        # 6. SUMMARY METRICS
        # ==========================================

        if selected_query == "1. Total Earthquake Records":

            st.metric(
                "Total Earthquake Records",
                f"{int(df.iloc[0]['total_earthquakes']):,}"
            )

        else:

            st.metric(
                "Number of Result Rows",
                f"{len(df):,}"
            )


        # ==========================================
        # 7. DISPLAY DATA TABLE
        # ==========================================

        st.subheader("📋 Query Results")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


        # ==========================================
        # 8. DISPLAY CHARTS
        # ==========================================

        st.subheader("📈 Data Visualization")

        if selected_query == "9. Earthquakes per Hour":

            chart_df = df.set_index("earthquake_hour")[
                ["total_earthquakes"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "19. Tsunamis per Year":

            chart_df = df.set_index("earthquake_year")[
                ["total_tsunami"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "5. Average Magnitude by Magnitude Type":

            chart_df = df.set_index("magType")[
                ["average_magnitude"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "11. Top 5 Places by Earthquake Count":

            chart_df = df.set_index("place")[
                ["total_earthquakes"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "13. Average Magnitude by Reporting Network":

            chart_df = df.set_index("net")[
                ["average_magnitude"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "14. Reviewed vs Automatic Earthquakes":

            chart_df = df.set_index("status")[
                ["total_earthquakes"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "15. Earthquakes by Event Type":

            chart_df = df.set_index("type")[
                ["total_earthquakes"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "20. Earthquakes by Status":

            chart_df = df.set_index("status")[
                ["alert_count"]
            ]

            st.bar_chart(chart_df)

        elif selected_query == "21. Top 5 Countries by Average Magnitude (Past 5 Years)":

            chart_df = df.set_index("country")[
                ["average_mag"]
            ]

            st.bar_chart(chart_df)


        # ==========================================
        # 9. DOWNLOAD RESULTS
        # ==========================================

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download Results as CSV",
            data=csv_data,
            file_name="earthquake_analysis.csv",
            mime="text/csv"
        )


except Exception as e:

    st.error(f"Error: {e}")

    st.info(
        "Please check your MySQL connection, "
        "table name, column names and SQL query."
    )


# ==========================================
# 10. FOOTER
# ==========================================

st.sidebar.markdown("---")
st.sidebar.success("Earthquake Dashboard")
st.sidebar.caption("Data Source: USGS Earthquake Data")