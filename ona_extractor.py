"""
ONA Data Extraction Module
Handles fetching data from ONA API
"""

import requests
import pandas as pd
from datetime import datetime
import json


class ONADataExtractor:
    """Extract data from ONA platform"""
    
    def __init__(self, api_token, base_url, form_id):
        self.api_token = api_token
        self.base_url = base_url
        self.form_id = form_id
        self.headers = {
            "Authorization": f"Token {api_token}",
            "Content-Type": "application/json"
        }
    
    def fetch_submissions(self):
        """Fetch all submissions from ONA"""
        try:
            url = f"{self.base_url}/data/{self.form_id}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                print(f"✓ Successfully fetched {len(df)} submissions from ONA")
                return df
            else:
                print(f"✗ Error fetching data: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"✗ Error connecting to ONA: {str(e)}")
            return None
    
    def load_sample_data(self):
        """Generate sample data for testing when ONA is not available"""
        import numpy as np
        from datetime import timedelta
        
        np.random.seed(42)
        n_records = 250
        
        districts = ["Mogadishu", "Baidoa", "Kismayo", "Garowe", "Hargeisa", 
                    "Bossaso", "Galkayo", "Beledweyne"]
        enumerators = ["Ahmed Hassan", "Fatima Mohamed", "Omar Ali", "Amina Ibrahim",
                      "Hassan Yusuf", "Halima Abdi", "Mohamed Sheikh", "Asli Ahmed"]
        
        base_date = datetime(2024, 11, 1)
        
        data = {
            '_id': range(1, n_records + 1),
            'district': np.random.choice(districts, n_records),
            'enumerator_name': np.random.choice(enumerators, n_records),
            'start_time': [base_date + timedelta(days=np.random.randint(0, 10),
                          hours=np.random.randint(8, 18),
                          minutes=np.random.randint(0, 60)) for _ in range(n_records)],
            'respondent_consent': np.random.choice(['yes', 'no', None], n_records, p=[0.85, 0.10, 0.05]),
            'household_size': np.random.choice([None] + list(range(1, 12)), n_records, p=[0.05] + [0.95/11]*11),
            'age': np.random.choice([None] + list(range(18, 80)), n_records, p=[0.08] + [0.92/62]*62),
            'income_level': np.random.choice(['low', 'medium', 'high', None], n_records, p=[0.4, 0.3, 0.25, 0.05]),
            'submission_date': [base_date + timedelta(days=np.random.randint(0, 10)) for _ in range(n_records)],
        }
        
        df = pd.DataFrame(data)
        
        # Add end_time and calculate duration
        durations = []
        for idx, row in df.iterrows():
            # 10% very short, 10% very long, 80% normal
            duration_type = np.random.choice(['short', 'normal', 'long'], p=[0.10, 0.80, 0.10])
            
            if duration_type == 'short':
                duration = np.random.randint(20, 50)
            elif duration_type == 'long':
                duration = np.random.randint(120, 180)
            else:
                duration = np.random.randint(50, 120)
            
            durations.append(duration)
        
        df['end_time'] = df['start_time'] + pd.to_timedelta(durations, unit='m')
        df['duration_minutes'] = durations
        
        # Add some incomplete records (missing end_time)
        incomplete_indices = np.random.choice(df.index, size=int(len(df) * 0.05), replace=False)
        df.loc[incomplete_indices, 'end_time'] = None
        df.loc[incomplete_indices, 'duration_minutes'] = None
        
        # Add GPS coordinates
        df['gps_latitude'] = np.random.uniform(0, 12, n_records)
        df['gps_longitude'] = np.random.uniform(41, 51, n_records)
        
        # Create some duplicates (5% of data)
        n_duplicates = int(len(df) * 0.05)
        duplicate_indices = np.random.choice(df.index, size=n_duplicates, replace=False)
        duplicates = df.loc[duplicate_indices].copy()
        duplicates['_id'] = range(n_records + 1, n_records + n_duplicates + 1)
        
        df = pd.concat([df, duplicates], ignore_index=True)
        
        print(f"✓ Generated {len(df)} sample records for testing")
        return df
    
    def get_data(self, use_sample=True):
        """Get data from ONA or use sample data"""
        if use_sample:
            return self.load_sample_data()
        else:
            return self.fetch_submissions()
