import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sqlalchemy import create_engine

DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME = "healthcare_user", "secure_password123", "localhost", "5433", "healthcare_pipeline"

def train_healthcare_model():
    print("--- Extracting Data from Postgres for Multi-Feature ML Training ---")
    conn_str = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(conn_str)
    
    df = pd.read_sql("SELECT * FROM cleaned_patient_records;", engine)
    
    if len(df) == 0:
        print("❌ No data found in database.")
        return
        
    # Feature Engineering
    df['Is_Smoker'] = df['Smoking'].apply(lambda x: 1 if x == 'Smoker' else 0)
    df['Is_Active'] = df['Exercise'].apply(lambda x: 1 if x == 'Active' else 0)
    
    # Target Logic (High risk if high BP, or older age combined with high BMI/Smoking flags)
    df['High_Risk_Target'] = (
        ((df['Systolic_BP'] >= 140) | (df['Diastolic_BP'] >= 90)) | 
        ((df['Age'] >= 55) & (df['BMI'] >= 28.0))
    ).astype(int)
    
    # EXPANDED FEATURES MATRIX
    X = df[['Age', 'BMI', 'Systolic_BP', 'Diastolic_BP', 'Is_Smoker', 'Is_Active']]
    y = df['High_Risk_Target']
    
    print("Training Advanced Random Forest Classifier Engine...")
    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X, y)
    
    # Overwrite old binary with advanced multi-feature model
    joblib.dump(model, "healthcare_model.pkl")
    print("✅ Advanced ML Engine optimization complete! Model saved as 'healthcare_model.pkl'.")

if __name__ == "__main__":
    train_healthcare_model()