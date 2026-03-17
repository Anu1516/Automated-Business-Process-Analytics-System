"""
Cycle Time Analyzer - Detailed cycle time analysis for business processes
"""

import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt


class CycleTimeAnalyzer:
    """
    Analyzes process cycle times to identify delays, trends, and optimization opportunities
    """

    def __init__(self, process_data):
        """
        Initialize with process data

        Args:
            process_data: DataFrame or path to CSV with process data
        """
        if isinstance(process_data, str):
            self.df = pd.read_csv(process_data)
        else:
            self.df = process_data

        self.df['start_date'] = pd.to_datetime(self.df['start_date'])
        self.df['end_date'] = pd.to_datetime(self.df['end_date'])
        self.df['cycle_time_days'] = (self.df['end_date'] - self.df['start_date']).dt.days

    def calculate_cycle_time_metrics(self):
        """
        Calculate comprehensive cycle time metrics

        Returns:
            dict: Cycle time statistics
        """
        cycle_times = self.df['cycle_time_days']

        metrics = {
            'mean': cycle_times.mean(),
            'median': cycle_times.median(),
            'std_dev': cycle_times.std(),
            'min': cycle_times.min(),
            'max': cycle_times.max(),
            'p25': cycle_times.quantile(0.25),
            'p75': cycle_times.quantile(0.75),
            'p90': cycle_times.quantile(0.90),
            'p95': cycle_times.quantile(0.95),
            'p99': cycle_times.quantile(0.99),
            'coefficient_of_variation': (cycle_times.std() / cycle_times.mean()) if cycle_times.mean() > 0 else 0
        }

        return metrics

    def analyze_by_department(self):
        """
        Analyze cycle times by department

        Returns:
            dict: Department-wise cycle time analysis
        """
        dept_analysis = {}

        for dept in self.df['department'].unique():
            dept_data = self.df[self.df['department'] == dept]['cycle_time_days']

            dept_analysis[dept] = {
                'count': len(dept_data),
                'mean': dept_data.mean(),
                'median': dept_data.median(),
                'p90': dept_data.quantile(0.90),
                'std_dev': dept_data.std()
            }

        return dept_analysis

    def analyze_by_process_type(self):
        """
        Analyze cycle times by process type

        Returns:
            dict: Process type cycle time analysis
        """
        process_analysis = {}

        for proc_type in self.df['process_type'].unique():
            proc_data = self.df[self.df['process_type'] == proc_type]['cycle_time_days']

            process_analysis[proc_type] = {
                'count': len(proc_data),
                'mean': proc_data.mean(),
                'median': proc_data.median(),
                'p90': proc_data.quantile(0.90),
                'min': proc_data.min(),
                'max': proc_data.max()
            }

        return process_analysis

    def identify_outliers(self, method='iqr', threshold=1.5):
        """
        Identify cycle time outliers

        Args:
            method: 'iqr' (Interquartile Range) or 'zscore'
            threshold: IQR multiplier (default 1.5) or Z-score threshold (default 1.5)

        Returns:
            DataFrame: Outlier processes
        """
        if method == 'iqr':
            Q1 = self.df['cycle_time_days'].quantile(0.25)
            Q3 = self.df['cycle_time_days'].quantile(0.75)
            IQR = Q3 - Q1

            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR

            outliers = self.df[
                (self.df['cycle_time_days'] < lower_bound) |
                (self.df['cycle_time_days'] > upper_bound)
            ]

        elif method == 'zscore':
            mean = self.df['cycle_time_days'].mean()
            std = self.df['cycle_time_days'].std()

            self.df['z_score'] = (self.df['cycle_time_days'] - mean) / std
            outliers = self.df[abs(self.df['z_score']) > threshold]

        return outliers[['process_id', 'process_type', 'department', 'cycle_time_days', 'status']]

    def calculate_trend(self, period='monthly'):
        """
        Calculate cycle time trends over time

        Args:
            period: 'daily', 'weekly', or 'monthly'

        Returns:
            DataFrame: Trend data with statistics
        """
        df_copy = self.df.copy()

        if period == 'monthly':
            df_copy['period'] = df_copy['start_date'].dt.to_period('M')
        elif period == 'weekly':
            df_copy['period'] = df_copy['start_date'].dt.to_period('W')
        else:
            df_copy['period'] = df_copy['start_date'].dt.to_period('D')

        trend = df_copy.groupby('period')['cycle_time_days'].agg([
            'count', 'mean', 'median', 'std',
            ('p90', lambda x: x.quantile(0.90))
        ]).reset_index()

        trend.columns = ['period', 'process_count', 'avg_cycle_time', 'median_cycle_time', 'std_dev', 'p90_cycle_time']

        # Calculate period-over-period change
        trend['pct_change'] = trend['avg_cycle_time'].pct_change() * 100

        return trend

    def compare_departments(self):
        """
        Compare cycle time performance across departments

        Returns:
            DataFrame: Comparative analysis
        """
        comparison = self.df.groupby('department')['cycle_time_days'].agg([
            'count',
            'mean',
            'median',
            ('p90', lambda x: x.quantile(0.90)),
            'std'
        ]).reset_index()

        comparison.columns = ['department', 'process_count', 'avg_cycle_time', 'median_cycle_time', 'p90_cycle_time', 'std_dev']

        # Rank departments
        comparison['rank'] = comparison['avg_cycle_time'].rank()

        return comparison.sort_values('avg_cycle_time')

    def sla_performance_analysis(self):
        """
        Analyze SLA performance

        Returns:
            dict: SLA metrics
        """
        if 'sla_met' not in self.df.columns:
            return {'error': 'SLA data not available'}

        total = len(self.df)
        met = len(self.df[self.df['sla_met'] == True])
        breached = len(self.df[self.df['sla_met'] == False])

        # Calculate by department
        dept_sla = self.df.groupby('department')['sla_met'].agg([
            'count',
            lambda x: (x == True).sum(),
            lambda x: (x == True).sum() / len(x) * 100
        ]).reset_index()
        dept_sla.columns = ['department', 'total', 'met_sla', 'compliance_rate']

        return {
            'overall': {
                'total_processes': total,
                'sla_met': met,
                'sla_breached': breached,
                'compliance_rate': (met / total * 100) if total > 0 else 0
            },
            'by_department': dept_sla.to_dict('records')
        }

    def calculate_target_metrics(self, target_cycle_time):
        """
        Calculate how many processes meet a target cycle time

        Args:
            target_cycle_time: Target cycle time in days

        Returns:
            dict: Target achievement metrics
        """
        total = len(self.df)
        meeting_target = len(self.df[self.df['cycle_time_days'] <= target_cycle_time])

        return {
            'target_cycle_time': target_cycle_time,
            'total_processes': total,
            'meeting_target': meeting_target,
            'target_achievement_rate': (meeting_target / total * 100) if total > 0 else 0,
            'avg_deviation': (self.df['cycle_time_days'] - target_cycle_time).mean()
        }

    def generate_report(self):
        """Generate comprehensive cycle time report"""
        report = {
            'overall_metrics': self.calculate_cycle_time_metrics(),
            'by_department': self.analyze_by_department(),
            'by_process_type': self.analyze_by_process_type(),
            'outliers_count': len(self.identify_outliers()),
            'trend_analysis': self.calculate_trend().to_dict('records'),
            'sla_performance': self.sla_performance_analysis()
        }

        return report

    def print_report(self):
        """Print formatted cycle time report"""
        print("\n" + "=" * 80)
        print("CYCLE TIME ANALYSIS REPORT")
        print("=" * 80)

        metrics = self.calculate_cycle_time_metrics()
        print("\n--- OVERALL CYCLE TIME METRICS ---")
        print(f"Mean: {metrics['mean']:.2f} days")
        print(f"Median: {metrics['median']:.2f} days")
        print(f"Std Dev: {metrics['std_dev']:.2f} days")
        print(f"Min: {metrics['min']:.2f} days")
        print(f"Max: {metrics['max']:.2f} days")
        print(f"P90: {metrics['p90']:.2f} days")
        print(f"P95: {metrics['p95']:.2f} days")
        print(f"Coefficient of Variation: {metrics['coefficient_of_variation']:.2f}")

        print("\n--- DEPARTMENT COMPARISON ---")
        dept_comparison = self.compare_departments()
        for _, row in dept_comparison.iterrows():
            print(f"\n{row['department']}:")
            print(f"  Processes: {row['process_count']}")
            print(f"  Avg Cycle Time: {row['avg_cycle_time']:.2f} days")
            print(f"  Median: {row['median_cycle_time']:.2f} days")
            print(f"  P90: {row['p90_cycle_time']:.2f} days")
            print(f"  Rank: #{int(row['rank'])}")

        outliers = self.identify_outliers()
        print(f"\n--- OUTLIERS ---")
        print(f"Total Outliers Identified: {len(outliers)}")

        sla = self.sla_performance_analysis()
        if 'error' not in sla:
            print(f"\n--- SLA PERFORMANCE ---")
            print(f"Overall Compliance Rate: {sla['overall']['compliance_rate']:.2f}%")
            print(f"SLA Met: {sla['overall']['sla_met']}")
            print(f"SLA Breached: {sla['overall']['sla_breached']}")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    # Example usage
    analyzer = CycleTimeAnalyzer('data/sample_hr_processes.csv')
    analyzer.print_report()
