import pandas as pd
from sqlalchemy import create_engine

# Database Connection
DB_USER = "healthcare_user"
DB_PASSWORD = "secure_password123"
DB_HOST = "localhost"
DB_PORT = "5433"
DB_NAME = "healthcare_pipeline"

def run_analytical_engine():
    print("--- Initializing Healthcare Analytical Engine ---")
    connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    # 1. Pull the entire cleaned dataset from Docker
    query = "SELECT * FROM cleaned_patient_records;"
    df = pd.read_sql(query, engine)
    
    total_patients = len(df)
    print(f"Analyzing metrics across {total_patients} active patient profiles...\n")
    
    # 2. Risk Calculation 1: Hypertension Risk Categories
    # Stage 2 Hypertension: Systolic >= 140 OR Diastolic >= 90
    high_bp = df[(df['Systolic_BP'] >= 140) | (df['Diastolic_BP'] >= 90)]
    hypertension_rate = (len(high_bp) / total_patients) * 100
    
    # 3. Risk Calculation 2: High-Risk Lifestyle Overlap
    # Patients who are classified as both a Smoker and Sedentary
    high_risk_lifestyle = df[(df['Smoking'] == 'Smoker') & (df['Exercise'] == 'Sedentary')]
    
    # 4. Generate Executive Insights Report
    print("==================================================")
    print("           EXECUTIVE HEALTH INSIGHTS REPORT        ")
    print("==================================================")
    print(f"• Total Patient Cohort Size : {total_patients} patients")
    print(f"• Hypertension Prevalence   : {hypertension_rate:.1f}% of population")
    print(f"• High-Risk Lifestyle Count : {len(high_risk_lifestyle)} patients (Smoker + Sedentary)")
    print("--------------------------------------------------")
    
    # 5. Breakdowns by Demographic Group (Example: Average age/BP per smoking category)
    print("\n[Cohort Breakdowns]")
    breakdown = df.groupby('Smoking')[['Systolic_BP', 'Diastolic_BP']].mean()
    print(breakdown.round(1))
    print("==================================================")

if __name__ == "__main__":
    try:
        run_analytical_engine()
    except Exception as e:
        print(f"❌ Analytics run failed: {e}")