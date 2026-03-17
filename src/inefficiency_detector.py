"""
Inefficiency Detector - Identifies bottlenecks and optimization opportunities
"""

import pandas as pd
import numpy as np
from typing import Dict, List

class InefficiencyDetector:
    def __init__(self, process_data):
        if isinstance(process_data, str):
            self.df = pd.read_csv(process_data)
        else:
            self.df = process_data.copy()

        self.df['cycle_time_days'] = (pd.to_datetime(self.df['end_date']) -
                                       pd.to_datetime(self.df['start_date'])).dt.days

    def detect_bottlenecks(self) -> List[Dict]:
        """Identify process bottlenecks"""
        bottlenecks = []

        if 'current_step' in self.df.columns:
            step_times = self.df.groupby('current_step')['cycle_time_days'].agg(['mean', 'count'])
            avg_time = step_times['mean'].mean()

            for step, row in step_times.iterrows():
                if row['mean'] > avg_time * 1.5 and row['count'] >= 5:
                    bottlenecks.append({
                        'step': step,
                        'avg_time': row['mean'],
                        'count': row['count'],
                        'impact': 'High' if row['mean'] > avg_time * 2 else 'Medium'
                    })

        return sorted(bottlenecks, key=lambda x: x['avg_time'], reverse=True)

    def identify_automation_opportunities(self) -> List[Dict]:
        """Find processes that can be automated"""
        opportunities = []

        if 'automation_level' in self.df.columns:
            manual_processes = self.df[self.df['automation_level'] == 'Manual']

            # Group by process type
            for proc_type in manual_processes['process_type'].unique():
                proc_data = manual_processes[manual_processes['process_type'] == proc_type]

                if len(proc_data) >= 10:  # Frequently repeated
                    opportunities.append({
                        'process_type': proc_type,
                        'frequency': len(proc_data),
                        'avg_time': proc_data['cycle_time_days'].mean(),
                        'potential_savings_hours': len(proc_data) * proc_data['cycle_time_days'].mean() * 8 * 0.7
                    })

        return sorted(opportunities, key=lambda x: x['potential_savings_hours'], reverse=True)

    def analyze_resource_utilization(self) -> Dict:
        """Analyze resource utilization patterns"""
        if 'assigned_to' not in self.df.columns:
            return {'error': 'Resource data not available'}

        resource_stats = self.df.groupby('assigned_to').agg({
            'process_id': 'count',
            'cycle_time_days': ['mean', 'sum']
        }).reset_index()

        resource_stats.columns = ['resource', 'process_count', 'avg_cycle_time', 'total_time']

        # Identify overloaded resources
        avg_workload = resource_stats['process_count'].mean()
        overloaded = resource_stats[resource_stats['process_count'] > avg_workload * 1.5]
        underutilized = resource_stats[resource_stats['process_count'] < avg_workload * 0.5]

        return {
            'total_resources': len(resource_stats),
            'avg_workload': avg_workload,
            'overloaded_resources': overloaded.to_dict('records'),
            'underutilized_resources': underutilized.to_dict('records')
        }

    def generate_recommendations(self) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        bottlenecks = self.detect_bottlenecks()
        if bottlenecks:
            recommendations.append(f"Address {len(bottlenecks)} bottleneck steps, starting with: {bottlenecks[0]['step']}")

        auto_ops = self.identify_automation_opportunities()
        if auto_ops:
            top_opp = auto_ops[0]
            recommendations.append(f"Automate '{top_opp['process_type']}' - potential savings: {top_opp['potential_savings_hours']:.0f} hours/year")

        resources = self.analyze_resource_utilization()
        if 'error' not in resources and resources.get('overloaded_resources'):
            recommendations.append(f"Rebalance workload for {len(resources['overloaded_resources'])} overloaded resources")

        return recommendations

if __name__ == "__main__":
    print("Inefficiency Detector Module")
