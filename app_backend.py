import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine

app = FastAPI(title="Smart Healthcare Predictive API Backend")

DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME = "healthcare_user", "secure_password123", "localhost", "5433", "healthcare_pipeline"
engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# Reload the new model artifact
model = joblib.load("healthcare_model.pkl")

# EXPANDED PYDANTIC MODEL SCHEMA
class PatientMetrics(BaseModel):
    age: int
    bmi: float
    systolic_bp: int
    diastolic_bp: int
    is_smoker: int
    is_active: int

@app.get("/")
def home():
    return {"status": "Online"}

@app.get("/analytics")
def get_historical_data():
    try:
        df = pd.read_sql("SELECT * FROM cleaned_patient_records;", engine)
        return df.to_dict(orient="records")
    except Exception as e:
        return {"error": str(e)}

@app.post("/predict")
def predict_cardio_risk(patient: PatientMetrics):
    # Map input explicitly to match the exact order of features trained in ml_engine.py
    input_data = pd.DataFrame([{
        'Age': patient.age,
        'BMI': patient.bmi,
        'Systolic_BP': patient.systolic_bp,
        'Diastolic_BP': patient.diastolic_bp,
        'Is_Smoker': patient.is_smoker,
        'Is_Active': patient.is_active
    }])
    
    prediction = int(model.predict(input_data)[0])
    probability = float(model.predict_proba(input_data)[0][1])
    
    return {
        "high_risk_prediction": prediction,
        "risk_probability": round(probability * 100, 2)
    }