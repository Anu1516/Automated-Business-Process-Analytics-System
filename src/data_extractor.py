"""
Data Extractor - SQL queries to extract process data from databases
"""

import pandas as pd
import sqlite3
from typing import Optional

class DataExtractor:
    """Extract process data from various sources"""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or ':memory:'

    def extract_hr_processes(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Extract HR process data"""
        query = f"""
        SELECT
            process_id,
            process_type,
            'HR' as department,
            employee_id,
            start_date,
            end_date,
            status,
            approval_status,
            approver_id,
            sla_met
        FROM hr_processes
        WHERE start_date >= '{start_date}'
          AND start_date <= '{end_date}'
        """

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df
        except Exception as e:
            print(f"Error: {e}")
            return pd.DataFrame()

    def extract_finance_processes(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Extract Finance process data"""
        query = f"""
        SELECT
            process_id,
            process_type,
            'Finance' as department,
            amount,
            cost_center,
            start_date,
            end_date,
            status,
            approval_status,
            approver_id,
            sla_met
        FROM finance_processes
        WHERE start_date >= '{start_date}'
          AND start_date <= '{end_date}'
        """

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df
        except Exception as e:
            print(f"Error: {e}")
            return pd.DataFrame()

    def extract_all_processes(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Extract all processes across departments"""
        hr_data = self.extract_hr_processes(start_date, end_date)
        finance_data = self.extract_finance_processes(start_date, end_date)

        # Combine all data
        all_data = pd.concat([hr_data, finance_data], ignore_index=True)
        return all_data

if __name__ == "__main__":
    print("Data Extractor Module")
