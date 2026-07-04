import os
import time
import shutil
import logging
import subprocess

# Setup Automation Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [ORCHESTRATOR] - %(levelname)s - %(message)s'
)

WATCH_DIR = "."
ARCHIVE_DIR = "./processed_archive"
TARGET_FILE = "patients_data.csv"
PIPELINE_SCRIPT = "etl_pipeline.py"

def setup_environment():
    """Ensure the archive folder exists."""
    if not os.path.exists(ARCHIVE_DIR):
        os.makedirs(ARCHIVE_DIR)
        logging.info(f"Created archive landing zone directory: {ARCHIVE_DIR}")

def watch_and_trigger():
    logging.info(f"System active. Monitoring directory for incoming '{TARGET_FILE}' drops...")
    
    # Simple continuous polling loop for automation
    try:
        while True:
            # Check if the target file has arrived/exists in the working directory
            if os.path.exists(os.path.join(WATCH_DIR, TARGET_FILE)):
                logging.info(f"Detected fresh file landing: '{TARGET_FILE}'. Triggering core pipeline execution...")
                
                # Execute the ETL pipeline script safely via a subprocess
                result = subprocess.run(["python", PIPELINE_SCRIPT], capture_output=True, text=True)
                
                if result.returncode == 0:
                    logging.info("Core ETL execution sub-process finished successfully.")
                    
                    # Archive the file with a unique timestamp to prevent collisions
                    timestamp = time.strftime("%Y%m%d-%H%M%S")
                    archive_name = f"patients_data_{timestamp}.csv"
                    shutil.move(os.path.join(WATCH_DIR, TARGET_FILE), os.path.join(ARCHIVE_DIR, archive_name))
                    logging.info(f"Archived source file cleanly to {ARCHIVE_DIR}/{archive_name}")
                else:
                    logging.error(f"ETL Execution errored out: {result.stderr}")
            
            # Sleep for a few seconds before checking again (lowers CPU impact)
            time.sleep(5)
            
    except KeyboardInterrupt:
        logging.info("Orchestrator monitoring loop manually paused by user.")

if __name__ == "__main__":
    setup_environment()
    watch_and_trigger()