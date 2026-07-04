import os
import logging
import pandas as pd
from sqlalchemy import create_engine

# Setup Professional Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline_governance.log"),  # Saves logs to a local file
        logging.StreamHandler()                          # Prints logs to your terminal
    ]
)

# Connection Configurations
DB_USER = "healthcare_user"
DB_PASSWORD = "secure_password123"
DB_HOST = "localhost"
DB_PORT = "5433"
DB_NAME = "healthcare_pipeline"

# 2. Extract Phase with Validation
def extract_data(file_path):
    logging.info("--- Extract Phase Initiated ---")
    if not os.path.exists(file_path):
        logging.error(f"Critical File Failure: Data source missing at {file_path}")
        raise FileNotFoundError(f"Could not find source file: {file_path}")
    
    df = pd.read_csv(file_path)
    logging.info(f"Extraction Successful. Retrieved {len(df)} patient rows.")
    return df

# 3. Transform Phase with Quality Gate (Data Governance)
def transform_data(df):
    logging.info("--- Transform Phase & Quality Gate Initiated ---")
    initial_count = len(df)
    
    # --- QUALITY GATE 1: Handle Missing/Null Values ---
    critical_columns = ['Blood_Pressure', 'Smoking', 'Exercise']
    
    # Identify corrupt rows missing key data
    corrupt_mask = df[critical_columns].isnull().any(axis=1)
    quarantined_df = df[corrupt_mask]
    
    if not quarantined_df.empty:
        logging.warning(f"Data Governance Alert: {len(quarantined_df)} broken records identified and quarantined.")
        quarantined_df.to_csv("quarantined_patients.csv", index=False) # Route bad data away from DB
        
        # Keep only valid records for processing
        df = df[~corrupt_mask].copy()
    
    # --- QUALITY GATE 2: Structured Safety Transformations ---
    try:
        if 'Blood_Pressure' in df.columns:
            logging.info("Parsing Blood_Pressure into discrete numerical metrics...")
            # Using safe string splitting to drop rows that aren't formatted as 'X/Y'
            valid_bp_mask = df['Blood_Pressure'].astype(str).str.contains(r'^\d+/\d+$', na=False)
            
            # Log any rows with bad format patterns
            invalid_bp_count = len(df) - valid_bp_mask.sum()
            if invalid_bp_count > 0:
                logging.warning(f"Skipping {invalid_bp_count} records due to unparseable blood pressure formats.")
                df = df[valid_bp_mask].copy()
            
            df[['Systolic_BP', 'Diastolic_BP']] = df['Blood_Pressure'].str.split('/', expand=True).astype(int)
            df.drop(columns=['Blood_Pressure'], inplace=True)
            
        # Clean mapping gates
        df['Smoking'] = df['Smoking'].map({'Yes': 'Smoker', 'No': 'Non-Smoker'})
        df['Exercise'] = df['Exercise'].map({'Yes': 'Active', 'No': 'Sedentary'})
        
    except Exception as trans_err:
        logging.error(f"Transformation engine stalled: {trans_err}")
        raise trans_err

    final_count = len(df)
    logging.info(f"Transformation Complete. Cleaned records remaining: {final_count} (Dropped: {initial_count - final_count})")
    return df

# 4. Load Phase
def load_data(df, table_name):
    logging.info("--- Load Phase Initiated ---")
    connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    try:
        logging.info("Opening database pipeline stream to Docker...")
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        logging.info(f"Data ingestion successful! Target table updated: '{table_name}'")
    except Exception as db_err:
        logging.error(f"Database Ingestion Failure: Could not commit block. Details: {db_err}")
        raise db_err

# Main Pipeline Runner
if __name__ == "__main__":
    try:
        csv_path = "patients_data.csv"
        target_table = "cleaned_patient_records"
        
        raw_data = extract_data(csv_path)
        processed_data = transform_data(raw_data)
        load_data(processed_data, target_table)
        
        logging.info("DATA PIPELINE RUN COMPLETED ACCORDING TO GOVERNANCE POLICIES \n")
        
    except Exception as e:
        logging.critical(f"Pipeline crashed during execution block: {e}\n")