"""
Data Quality Checker Module
Performs all quality checks on the data
"""

import pandas as pd
import numpy as np


class DataQualityChecker:
    """Comprehensive data quality checking"""
    
    def __init__(self, df, min_duration=50, max_duration=120):
        self.df = df.copy()
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.quality_report = {}
    
    def check_duplicates(self):
        """Identify duplicate submissions"""
        # Check for duplicates based on key fields
        duplicate_cols = ['district', 'enumerator_name', 'start_time']
        available_cols = [col for col in duplicate_cols if col in self.df.columns]
        
        if available_cols:
            duplicates = self.df[self.df.duplicated(subset=available_cols, keep=False)]
            
            self.quality_report['duplicates'] = {
                'count': len(duplicates),
                'data': duplicates,
                'percentage': (len(duplicates) / len(self.df) * 100) if len(self.df) > 0 else 0
            }
            
            print(f"✓ Found {len(duplicates)} duplicate records ({self.quality_report['duplicates']['percentage']:.1f}%)")
        else:
            self.quality_report['duplicates'] = {'count': 0, 'data': pd.DataFrame(), 'percentage': 0}
        
        return duplicates if 'duplicates' in locals() else pd.DataFrame()
    
    def check_duration(self):
        """Flag submissions with duration issues"""
        if 'duration_minutes' in self.df.columns:
            # Remove null durations first
            df_with_duration = self.df[self.df['duration_minutes'].notna()].copy()
            
            too_short = df_with_duration[df_with_duration['duration_minutes'] < self.min_duration]
            too_long = df_with_duration[df_with_duration['duration_minutes'] > self.max_duration]
            
            flagged = pd.concat([too_short, too_long])
            
            self.quality_report['duration_issues'] = {
                'too_short': len(too_short),
                'too_long': len(too_long),
                'total_flagged': len(flagged),
                'data': flagged,
                'percentage': (len(flagged) / len(df_with_duration) * 100) if len(df_with_duration) > 0 else 0
            }
            
            print(f"✓ Duration check: {len(too_short)} too short, {len(too_long)} too long")
        else:
            self.quality_report['duration_issues'] = {
                'too_short': 0, 'too_long': 0, 'total_flagged': 0,
                'data': pd.DataFrame(), 'percentage': 0
            }
        
        return flagged if 'flagged' in locals() else pd.DataFrame()
    
    def check_missing_values(self):
        """Identify enumerators with missing values"""
        if 'enumerator_name' not in self.df.columns:
            self.quality_report['missing_values'] = {}
            return pd.DataFrame()
        
        enumerator_missing = {}
        
        for enumerator in self.df['enumerator_name'].unique():
            if pd.isna(enumerator):
                continue
                
            enumerator_data = self.df[self.df['enumerator_name'] == enumerator]
            
            # Calculate missing values for each column
            missing_info = {}
            total_missing = 0
            
            for col in enumerator_data.columns:
                missing_count = enumerator_data[col].isna().sum()
                if missing_count > 0:
                    missing_info[col] = {
                        'count': int(missing_count),
                        'percentage': float(missing_count / len(enumerator_data) * 100)
                    }
                    total_missing += missing_count
            
            if missing_info:
                enumerator_missing[enumerator] = {
                    'total_missing': total_missing,
                    'records_count': len(enumerator_data),
                    'missing_by_field': missing_info,
                    'missing_rate': float(total_missing / (len(enumerator_data) * len(enumerator_data.columns)) * 100)
                }
        
        self.quality_report['missing_values'] = enumerator_missing
        print(f"✓ Analyzed missing values for {len(enumerator_missing)} enumerators")
        
        return enumerator_missing
    
    def check_incomplete_submissions(self):
        """Flag incomplete submissions"""
        required_fields = ['district', 'enumerator_name', 'start_time', 'end_time', 'respondent_consent']
        available_required = [f for f in required_fields if f in self.df.columns]
        
        if not available_required:
            self.quality_report['incomplete'] = {'count': 0, 'data': pd.DataFrame()}
            return pd.DataFrame()
        
        # Check for any null values in required fields
        incomplete_mask = self.df[available_required].isna().any(axis=1)
        incomplete = self.df[incomplete_mask].copy()
        
        # Add details about which fields are missing
        if len(incomplete) > 0 and 'enumerator_name' in incomplete.columns:
            incomplete['missing_fields'] = incomplete[available_required].apply(
                lambda row: ', '.join([col for col in available_required if pd.isna(row[col])]),
                axis=1
            )
            
            # Group by enumerator
            incomplete_by_enum = incomplete.groupby('enumerator_name').agg({
                '_id': 'count',
                'missing_fields': lambda x: '; '.join(x)
            }).rename(columns={'_id': 'incomplete_count'})
        else:
            incomplete_by_enum = pd.DataFrame()
        
        self.quality_report['incomplete'] = {
            'count': len(incomplete),
            'data': incomplete,
            'by_enumerator': incomplete_by_enum,
            'percentage': (len(incomplete) / len(self.df) * 100) if len(self.df) > 0 else 0
        }
        
        print(f"✓ Found {len(incomplete)} incomplete submissions ({self.quality_report['incomplete']['percentage']:.1f}%)")
        
        return incomplete
    
    def calculate_daily_trends(self):
        """Calculate daily submission trends"""
        if 'submission_date' in self.df.columns:
            self.df['submission_date'] = pd.to_datetime(self.df['submission_date'])
            
            daily_counts = self.df.groupby(
                self.df['submission_date'].dt.date
            ).size().reset_index(name='submissions')
            
            daily_counts.columns = ['date', 'submissions']
            
            self.quality_report['daily_trends'] = daily_counts
            print(f"✓ Calculated trends for {len(daily_counts)} days")
        else:
            self.quality_report['daily_trends'] = pd.DataFrame()
        
        return self.quality_report.get('daily_trends', pd.DataFrame())
    
    def calculate_completion_by_district(self):
        """Calculate completion rates by district"""
        if 'district' not in self.df.columns:
            self.quality_report['completion_by_district'] = pd.DataFrame()
            return pd.DataFrame()
        
        required_fields = ['end_time', 'respondent_consent']
        available_fields = [f for f in required_fields if f in self.df.columns]
        
        if not available_fields:
            self.quality_report['completion_by_district'] = pd.DataFrame()
            return pd.DataFrame()
        
        district_stats = []
        
        for district in self.df['district'].unique():
            if pd.isna(district):
                continue
                
            district_data = self.df[self.df['district'] == district]
            total = len(district_data)
            
            # Count complete records (no missing values in required fields)
            complete = district_data[available_fields].notna().all(axis=1).sum()
            completion_rate = (complete / total * 100) if total > 0 else 0
            
            district_stats.append({
                'district': district,
                'total_submissions': total,
                'complete_submissions': complete,
                'completion_rate': completion_rate,
                'incomplete_submissions': total - complete
            })
        
        completion_df = pd.DataFrame(district_stats).sort_values('completion_rate', ascending=False)
        
        self.quality_report['completion_by_district'] = completion_df
        print(f"✓ Calculated completion rates for {len(completion_df)} districts")
        
        return completion_df
    
    def run_all_checks(self):
        """Run all quality checks"""
        print("\n" + "="*60)
        print("RUNNING DATA QUALITY CHECKS")
        print("="*60 + "\n")
        
        self.check_duplicates()
        self.check_duration()
        self.check_missing_values()
        self.check_incomplete_submissions()
        self.calculate_daily_trends()
        self.calculate_completion_by_district()
        
        print("\n" + "="*60)
        print("QUALITY CHECKS COMPLETE")
        print("="*60 + "\n")
        
        return self.quality_report
