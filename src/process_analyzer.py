"""
Process Analyzer - Analyzes business processes across HR, Finance, Logistics, and Procurement
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class ProcessAnalyzer:
    """
    Analyzes end-to-end business processes to identify inefficiencies,
    measure cycle times, and track compliance rates.
    """

    def __init__(self, process_data_path):
        """
        Initialize ProcessAnalyzer with process data

        Args:
            process_data_path: Path to CSV file containing process data
        """
        self.df = pd.read_csv(process_data_path)
        self.df['start_date'] = pd.to_datetime(self.df['start_date'])
        self.df['end_date'] = pd.to_datetime(self.df['end_date'])
        self.df['cycle_time_days'] = (self.df['end_date'] - self.df['start_date']).dt.days

    def analyze_process_efficiency(self):
        """
        Calculate process efficiency metrics

        Returns:
            dict: Efficiency metrics by process type and department
        """
        results = {
            'overall_metrics': self._calculate_overall_metrics(),
            'by_department': self._calculate_department_metrics(),
            'by_process_type': self._calculate_process_type_metrics(),
            'bottlenecks': self._identify_bottlenecks()
        }

        return results

    def _calculate_overall_metrics(self):
        """Calculate overall process metrics"""
        total_processes = len(self.df)
        completed = len(self.df[self.df['status'] == 'Completed'])

        metrics = {
            'total_processes': total_processes,
            'completed_processes': completed,
            'completion_rate': (completed / total_processes * 100) if total_processes > 0 else 0,
            'avg_cycle_time': self.df['cycle_time_days'].mean(),
            'median_cycle_time': self.df['cycle_time_days'].median(),
            'p90_cycle_time': self.df['cycle_time_days'].quantile(0.90),
            'sla_compliance_rate': self._calculate_sla_compliance()
        }

        return metrics

    def _calculate_department_metrics(self):
        """Calculate metrics grouped by department"""
        dept_metrics = {}

        for dept in self.df['department'].unique():
            dept_data = self.df[self.df['department'] == dept]

            dept_metrics[dept] = {
                'total_processes': len(dept_data),
                'avg_cycle_time': dept_data['cycle_time_days'].mean(),
                'completion_rate': (len(dept_data[dept_data['status'] == 'Completed']) / len(dept_data) * 100),
                'sla_breach_count': len(dept_data[dept_data['sla_met'] == False])
            }

        return dept_metrics

    def _calculate_process_type_metrics(self):
        """Calculate metrics grouped by process type"""
        process_metrics = {}

        for process_type in self.df['process_type'].unique():
            process_data = self.df[self.df['process_type'] == process_type]

            process_metrics[process_type] = {
                'count': len(process_data),
                'avg_cycle_time': process_data['cycle_time_days'].mean(),
                'min_cycle_time': process_data['cycle_time_days'].min(),
                'max_cycle_time': process_data['cycle_time_days'].max(),
                'std_dev': process_data['cycle_time_days'].std()
            }

        return process_metrics

    def _calculate_sla_compliance(self):
        """Calculate SLA compliance rate"""
        if 'sla_met' not in self.df.columns:
            return None

        total = len(self.df)
        met_sla = len(self.df[self.df['sla_met'] == True])

        return (met_sla / total * 100) if total > 0 else 0

    def _identify_bottlenecks(self):
        """
        Identify process bottlenecks based on cycle time outliers

        Returns:
            list: Process steps that are bottlenecks
        """
        if 'current_step' not in self.df.columns:
            return []

        # Group by current step and calculate average time
        step_times = self.df.groupby('current_step')['cycle_time_days'].agg(['mean', 'count']).reset_index()

        # Identify steps with above-average cycle time and significant volume
        avg_time = step_times['mean'].mean()
        bottlenecks = step_times[
            (step_times['mean'] > avg_time * 1.5) &
            (step_times['count'] >= 5)
        ].sort_values('mean', ascending=False)

        return bottlenecks.to_dict('records')

    def calculate_automation_rate(self):
        """
        Calculate the percentage of automated vs manual process steps

        Returns:
            dict: Automation metrics
        """
        if 'automation_level' not in self.df.columns:
            return {'error': 'automation_level column not found'}

        total = len(self.df)
        automated = len(self.df[self.df['automation_level'] == 'Automated'])
        semi_automated = len(self.df[self.df['automation_level'] == 'Semi-Automated'])
        manual = len(self.df[self.df['automation_level'] == 'Manual'])

        return {
            'total_processes': total,
            'automated_count': automated,
            'semi_automated_count': semi_automated,
            'manual_count': manual,
            'automation_rate': (automated / total * 100) if total > 0 else 0,
            'semi_automation_rate': (semi_automated / total * 100) if total > 0 else 0,
            'manual_rate': (manual / total * 100) if total > 0 else 0
        }

    def analyze_trends(self, time_period='monthly'):
        """
        Analyze process trends over time

        Args:
            time_period: 'daily', 'weekly', or 'monthly'

        Returns:
            DataFrame: Trend data
        """
        if time_period == 'monthly':
            self.df['period'] = self.df['start_date'].dt.to_period('M')
        elif time_period == 'weekly':
            self.df['period'] = self.df['start_date'].dt.to_period('W')
        else:
            self.df['period'] = self.df['start_date'].dt.to_period('D')

        trends = self.df.groupby('period').agg({
            'process_id': 'count',
            'cycle_time_days': ['mean', 'median'],
            'sla_met': lambda x: (x == True).sum() / len(x) * 100
        }).reset_index()

        trends.columns = ['period', 'process_count', 'avg_cycle_time', 'median_cycle_time', 'sla_compliance_rate']

        return trends

    def generate_summary_report(self):
        """Generate a comprehensive summary report"""
        overall = self._calculate_overall_metrics()
        by_dept = self._calculate_department_metrics()
        bottlenecks = self._identify_bottlenecks()
        automation = self.calculate_automation_rate()

        report = {
            'report_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'overall_metrics': overall,
            'department_metrics': by_dept,
            'bottlenecks': bottlenecks,
            'automation_metrics': automation
        }

        return report

    def print_summary(self):
        """Print a formatted summary of the analysis"""
        report = self.generate_summary_report()

        print("=" * 80)
        print("BUSINESS PROCESS ANALYTICS SUMMARY REPORT")
        print("=" * 80)
        print(f"\nReport Generated: {report['report_date']}")

        print("\n--- OVERALL METRICS ---")
        overall = report['overall_metrics']
        print(f"Total Processes: {overall['total_processes']}")
        print(f"Completed Processes: {overall['completed_processes']}")
        print(f"Completion Rate: {overall['completion_rate']:.2f}%")
        print(f"Average Cycle Time: {overall['avg_cycle_time']:.2f} days")
        print(f"Median Cycle Time: {overall['median_cycle_time']:.2f} days")
        print(f"P90 Cycle Time: {overall['p90_cycle_time']:.2f} days")
        if overall['sla_compliance_rate']:
            print(f"SLA Compliance Rate: {overall['sla_compliance_rate']:.2f}%")

        print("\n--- DEPARTMENT PERFORMANCE ---")
        for dept, metrics in report['department_metrics'].items():
            print(f"\n{dept}:")
            print(f"  Total Processes: {metrics['total_processes']}")
            print(f"  Avg Cycle Time: {metrics['avg_cycle_time']:.2f} days")
            print(f"  Completion Rate: {metrics['completion_rate']:.2f}%")
            print(f"  SLA Breaches: {metrics['sla_breach_count']}")

        print("\n--- BOTTLENECKS IDENTIFIED ---")
        if report['bottlenecks']:
            for bottleneck in report['bottlenecks'][:5]:
                print(f"  {bottleneck['current_step']}: {bottleneck['mean']:.2f} days avg ({bottleneck['count']} processes)")
        else:
            print("  No significant bottlenecks identified")

        print("\n--- AUTOMATION METRICS ---")
        auto = report['automation_metrics']
        if 'error' not in auto:
            print(f"Automation Rate: {auto['automation_rate']:.2f}%")
            print(f"Semi-Automated: {auto['semi_automation_rate']:.2f}%")
            print(f"Manual: {auto['manual_rate']:.2f}%")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    # Example usage
    analyzer = ProcessAnalyzer('data/sample_hr_processes.csv')
    analyzer.print_summary()
