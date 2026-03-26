import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1/text_to_hql")

st.set_page_config(
    page_title="Flight Aviation Copilot",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Flight Aviation Text-to-SQL Copilot")
st.markdown("Ask questions about flight data in plain English. Powered by **DeepSeek** and **Apache Hive**.")

with st.sidebar:
    st.header("⚙️ Database Configuration")
    db_name = st.text_input("Hive Database Name", value="aviation")
    st.markdown("---")
    st.write("💡 **Tip:** Specify tables to avoid hallucination")
    tables_input = st.text_input(
        "Target Tables (comma-separated)",
        value="flights,airports,runways",
        placeholder="e.g., flights, airports"
    )
    st.markdown("---")
    st.write("📋 **Example Questions:**")
    st.info("What is the average fare per airline?")
    st.info("Which airports have the most flights?")
    st.info("Show me the top 10 most expensive routes")
    st.info("Compare Boeing vs Airbus average fares")

user_query = st.text_area(
    "✍️ Enter your flight data question",
    height=150,
    placeholder="e.g., What is the average ticket price for each airline?"
)

if st.button("🚀 Generate & Execute HQL", type="primary", use_container_width=True):
    if not user_query.strip():
        st.warning("⚠️ Please enter a question!")
    else:
        target_tables = [t.strip() for t in tables_input.split(",")] if tables_input.strip() else []
        payload = {
            "db_name": db_name,
            "target_tables": target_tables,
            "user_query": user_query
        }

        with st.spinner("🧠 Generating HQL and executing query..."):
            try:
                response = requests.post(BACKEND_URL, json=payload, timeout=360)

                if response.status_code == 200:
                    result = response.json()
                    st.success("✅ Query executed successfully!")

                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.subheader("📝 Generated HQL")
                        st.code(result.get("generated_hql", ""), language="sql")
                    with col2:
                        st.subheader("⏱️ Execution Details")
                        st.metric("Execution Time", f"{result.get('execution_time_ms')} ms")
                        attempts = result.get("correction_attempts", 0)
                        if attempts > 0:
                            st.metric("Auto-corrections", attempts)

                    st.divider()
                    st.subheader("📊 Query Results")
                    data = result.get("data")
                    if data:
                        st.dataframe(data, use_container_width=True)
                    else:
                        st.info("Query executed but returned 0 rows.")

                    with st.expander("🔍 Raw API Response"):
                        st.json(result)

                elif response.status_code == 400:
                    st.error(f"⚠️ Error: {response.json().get('detail')}")
                else:
                    st.error(f"❌ Server Error ({response.status_code}): {response.text}")

            except requests.exceptions.ConnectionError:
                st.error(f"⚠️ Cannot connect to backend at {BACKEND_URL}")
            except requests.exceptions.Timeout:
                st.error("⚠️ Request timed out!")
            except Exception as e:
                st.error(f"⚠️ Unexpected error: {str(e)}")
