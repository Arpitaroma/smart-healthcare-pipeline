import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Smart Healthcare Dashboard", layout="wide")

BACKEND_URL = "http://127.0.0.1:8000"

st.title("Smart Healthcare Pipeline & Analytics Dashboard")
st.markdown("Real-time clinical insights and predictive machine learning models powered by Docker and PostgreSQL.")
st.write("---")

# Fetch data for metrics and table
try:
    response = requests.get(f"{BACKEND_URL}/analytics")
    if response.status_code == 200 and "error" not in response.json():
        data = response.json()
        df = pd.DataFrame(data)
        
        # --- NEW: STATISTICAL METRIC CARDS LAYER ---
        total_patients = len(df)
        avg_systolic = round(df["Systolic_BP"].mean(), 1) if total_patients > 0 else 0
        
        # Calculate how many patients have high blood pressure metrics
        high_bp_count = len(df[(df["Systolic_BP"] >= 140) | (df["Diastolic_BP"] >= 90)]) if total_patients > 0 else 0
        
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            st.metric(label="Total Tracked Cohort Size", value=f"{total_patients} Patients")
        with m_col2:
            st.metric(label="Cohort Average Systolic BP", value=f"{avg_systolic} mmHg")
        with m_col3:
            st.metric(label="High Risk BP Flags Detected", value=f"{high_bp_count} Cases", delta=f"{high_bp_count} urgent" if high_bp_count > 0 else "0 urgent", delta_color="inverse")
        
        st.write("---")
    else:
        df = pd.DataFrame()
        st.warning("Could not load data for metrics. Check backend endpoint connectivity.")
except Exception:
    df = pd.DataFrame()
    st.error("Backend Server offline. Start the backend app to view database metrics.")

# Layout columns for data and prediction form
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📊 Live Database Cohorts")
    if not df.empty:
        # Display interactive data frame
        st.dataframe(df, use_container_width=True)
        
        st.subheader("Blood Pressure Metrics Dispersion")
        st.scatter_chart(df, x="Systolic_BP", y="Diastolic_BP", color="Smoking")
    else:
        st.info("No records available to display.")

with col2:
    st.header("🧠 AI Cardio-Risk Prediction Engine")
    st.write("Enter fresh patient diagnostic signs to compute automated clinical risk diagnostics.")
    
    # Updated Inputs to include Age and BMI for Phase 2 readiness
    age = st.number_input("Patient Age (Years)", min_value=1, max_value=120, value=45)
    bmi = st.number_input("Body Mass Index (BMI)", min_value=10.0, max_value=60.0, value=24.5, step=0.1)
    sbp = st.number_input("Systolic Blood Pressure (mmHg)", min_value=70, max_value=220, value=120)
    dbp = st.number_input("Diastolic Blood Pressure (mmHg)", min_value=40, max_value=130, value=80)
    
    smoker_opt = st.selectbox("Smoking Habits Status", ["Non-Smoker", "Smoker"])
    active_opt = st.selectbox("Physical Activity Profile", ["Active", "Sedentary"])
    
    # Translate configurations into numeric bits for ML compatibility
    smoker_val = 1 if smoker_opt == "Smoker" else 0
    active_val = 1 if active_opt == "Active" else 0

    if st.button("Run ML Assessment Diagnostic", type="primary"):
        # Payload includes age and bmi now
        payload = {
            "age": age,
            "bmi": bmi,
            "systolic_bp": sbp,
            "diastolic_bp": dbp,
            "is_smoker": smoker_val,
            "is_active": active_val
        }
        
        try:
            res = requests.post(f"{BACKEND_URL}/predict", json=payload).json()
            
            st.write("---")
            st.subheader("Diagnostic Output Results:")
            if "error" in res:
                st.error(res["error"])
            else:
                st.metric(label="Calculated Cardiovascular Risk Chance", value=f"{res['risk_probability']}%")
                
                if res['high_risk_prediction'] == 1:
                    st.error("🚨 HIGH RISK ALERT: Patient manifests critical clinical markers requiring observation.")
                else:
                    st.success("✅ LOW RISK STATUS: Patient thresholds are within nominal ranges.")
        except Exception as e:
            st.error(f"Failed to fetch response from API. Verification breakdown: {e}")