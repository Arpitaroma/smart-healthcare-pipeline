import pandas as pd
from sqlalchemy import create_engine

# Connection Configurations (Matching our working Port 5433 setup)
DB_USER = "healthcare_user"
DB_PASSWORD = "secure_password123"
DB_HOST = "localhost"
DB_PORT = "5433"
DB_NAME = "healthcare_pipeline"

def check_database():
    print("--- Connecting to Docker Database for Validation ---")
    connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    # Query the first 5 records from the database table
    query = "SELECT * FROM cleaned_patient_records LIMIT 5;"
    
    try:
        df = pd.read_sql(query, engine)
        print("\n✅ Connection Successful! Here is a sample of your cleaned data in Postgres:\n")
        print(df.to_string())
        print(f"\nTotal columns in database: {list(df.columns)}")
    except Exception as e:
        print(f"\n❌ Validation failed: {e}")

if __name__ == "__main__":
    check_database()