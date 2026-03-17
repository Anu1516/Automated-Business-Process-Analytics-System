"""
Generate realistic sample business process data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_process_data(n_processes=500):
    """Generate sample business process data"""
    np.random.seed(42)
    random.seed(42)

    departments = ['HR', 'Finance', 'Logistics', 'Procurement']
    process_types = {
        'HR': ['Onboarding', 'Leave Request', 'Performance Review', 'Termination'],
        'Finance': ['Expense Claim', 'Invoice Processing', 'Budget Approval', 'Payment'],
        'Logistics': ['Shipping', 'Inventory Transfer', 'Warehouse Receipt'],
        'Procurement': ['Purchase Order', 'RFQ', 'Vendor Onboarding', 'Contract Renewal']
    }

    statuses = ['Pending', 'In Progress', 'Completed', 'Cancelled']
    approval_statuses = ['Pending', 'Approved', 'Rejected']
    automation_levels = ['Manual', 'Semi-Automated', 'Automated']

    data = []
    start_base = datetime(2023, 1, 1)

    for i in range(n_processes):
        dept = random.choice(departments)
        proc_type = random.choice(process_types[dept])
        start_date = start_base + timedelta(days=random.randint(0, 365))
        cycle_days = random.randint(1, 30)
        end_date = start_date + timedelta(days=cycle_days)

        sla_days = {'HR': 10, 'Finance': 7, 'Logistics': 5, 'Procurement': 14}[dept]
        sla_met = cycle_days <= sla_days

        data.append({
            'process_id': f'PROC-{i+1:05d}',
            'process_type': proc_type,
            'department': dept,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'status': random.choice(statuses),
            'approval_status': random.choice(approval_statuses),
            'approval_count': random.randint(1, 4),
            'approver_id': f'USER{random.randint(1, 20):03d}',
            'created_by': f'USER{random.randint(1, 20):03d}',
            'modified_by': f'USER{random.randint(1, 20):03d}',
            'created_date': start_date.strftime('%Y-%m-%d'),
            'modified_date': end_date.strftime('%Y-%m-%d'),
            'sla_met': sla_met,
            'current_step': random.choice(['Initiation', 'Approval', 'Processing', 'Completion']),
            'automation_level': random.choice(automation_levels),
            'assigned_to': f'USER{random.randint(1, 20):03d}',
            'has_documentation': random.choice([True, False]),
            'archived': False
        })

        # Add department-specific fields
        if dept == 'Finance':
            data[-1]['amount'] = round(random.uniform(100, 50000), 2)
            data[-1]['cost_center'] = f'CC{random.randint(1, 10):03d}'
        elif dept == 'HR':
            data[-1]['employee_id'] = f'EMP{random.randint(1, 500):04d}'
        elif dept == 'Logistics':
            data[-1]['tracking_number'] = f'TRK{random.randint(10000, 99999)}'
            data[-1]['destination'] = random.choice(['Warehouse A', 'Warehouse B', 'Customer'])
        elif dept == 'Procurement':
            data[-1]['vendor_id'] = f'VEN{random.randint(1, 50):03d}'
            data[-1]['purchase_order_number'] = f'PO{random.randint(10000, 99999)}'

    df = pd.DataFrame(data)

    # Save to CSV
    output_path = 'data/sample_process_data.csv'
    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Generated {len(df)} sample process records")
    print(f"Saved to: {output_path}")
    print(f"\nDepartment breakdown:")
    print(df['department'].value_counts())

    return df

if __name__ == "__main__":
    generate_process_data()
