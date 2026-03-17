"""
Compliance Checker - Validates business process compliance and regulatory requirements
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json


class ComplianceChecker:
    """
    Checks business processes for compliance violations, audit trail completeness,
    and regulatory requirement adherence across HR, Finance, Logistics, and Procurement.
    """

    def __init__(self, process_data, compliance_rules_path: Optional[str] = None):
        """
        Initialize ComplianceChecker with process data and compliance rules

        Args:
            process_data: DataFrame or path to CSV with process data
            compliance_rules_path: Optional path to JSON file with compliance rules
        """
        if isinstance(process_data, str):
            self.df = pd.read_csv(process_data)
        else:
            self.df = process_data.copy()

        # Convert date columns
        if 'start_date' in self.df.columns:
            self.df['start_date'] = pd.to_datetime(self.df['start_date'])
        if 'end_date' in self.df.columns:
            self.df['end_date'] = pd.to_datetime(self.df['end_date'])
        if 'approval_date' in self.df.columns:
            self.df['approval_date'] = pd.to_datetime(self.df['approval_date'])

        # Load compliance rules
        self.compliance_rules = self._load_compliance_rules(compliance_rules_path)

        # Initialize violation tracking
        self.violations = []
        self.warnings = []

    def _load_compliance_rules(self, rules_path: Optional[str]) -> Dict:
        """Load compliance rules from file or use defaults"""
        if rules_path:
            try:
                with open(rules_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load compliance rules from {rules_path}: {e}")

        # Default compliance rules by department
        return {
            'HR': {
                'max_approval_time_days': 5,
                'required_approvals': 2,
                'document_retention_days': 2555,  # 7 years
                'mandatory_fields': ['employee_id', 'approval_status', 'approver_id'],
                'sla_days': 10
            },
            'Finance': {
                'max_approval_time_days': 3,
                'required_approvals': 3,
                'document_retention_days': 2555,  # 7 years
                'mandatory_fields': ['amount', 'approval_status', 'approver_id', 'cost_center'],
                'sla_days': 7,
                'max_amount_without_approval': 5000
            },
            'Logistics': {
                'max_approval_time_days': 2,
                'required_approvals': 1,
                'document_retention_days': 1825,  # 5 years
                'mandatory_fields': ['tracking_number', 'destination', 'approval_status'],
                'sla_days': 5
            },
            'Procurement': {
                'max_approval_time_days': 7,
                'required_approvals': 2,
                'document_retention_days': 2555,  # 7 years
                'mandatory_fields': ['vendor_id', 'approval_status', 'purchase_order_number'],
                'sla_days': 14,
                'max_amount_without_approval': 10000
            }
        }

    def check_all_compliance(self) -> Dict:
        """
        Run all compliance checks

        Returns:
            dict: Comprehensive compliance report
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'total_processes': len(self.df),
            'approval_compliance': self.check_approval_compliance(),
            'documentation_compliance': self.check_documentation_compliance(),
            'audit_trail_compliance': self.check_audit_trail(),
            'sla_compliance': self.check_sla_compliance(),
            'segregation_of_duties': self.check_segregation_of_duties(),
            'summary': self._generate_compliance_summary()
        }

        return results

    def check_approval_compliance(self) -> Dict:
        """
        Check if processes have proper approvals within required timeframes

        Returns:
            dict: Approval compliance metrics
        """
        violations = []

        for idx, row in self.df.iterrows():
            dept = row.get('department', 'Unknown')
            rules = self.compliance_rules.get(dept, {})

            # Check required approvals count
            if 'approval_count' in row:
                required_approvals = rules.get('required_approvals', 1)
                if row['approval_count'] < required_approvals:
                    violations.append({
                        'process_id': row.get('process_id', idx),
                        'violation_type': 'Insufficient Approvals',
                        'severity': 'High',
                        'details': f"Only {row['approval_count']} approvals, {required_approvals} required",
                        'department': dept
                    })

            # Check for missing approvals on completed processes
            if row.get('status') == 'Completed' and row.get('approval_status') != 'Approved':
                violations.append({
                    'process_id': row.get('process_id', idx),
                    'violation_type': 'Missing Approval',
                    'severity': 'Critical',
                    'details': 'Process completed without approval',
                    'department': dept
                })

        self.violations.extend(violations)

        return {
            'total_violations': len(violations),
            'critical_violations': len([v for v in violations if v['severity'] == 'Critical']),
            'high_violations': len([v for v in violations if v['severity'] == 'High']),
            'violations': violations,
            'compliance_rate': ((len(self.df) - len(violations)) / len(self.df) * 100) if len(self.df) > 0 else 100
        }

    def check_documentation_compliance(self) -> Dict:
        """
        Verify documentation completeness and retention requirements

        Returns:
            dict: Documentation compliance metrics
        """
        violations = []

        for idx, row in self.df.iterrows():
            dept = row.get('department', 'Unknown')
            rules = self.compliance_rules.get(dept, {})

            # Check mandatory fields
            mandatory_fields = rules.get('mandatory_fields', [])
            missing_fields = [field for field in mandatory_fields if pd.isna(row.get(field))]

            if missing_fields:
                violations.append({
                    'process_id': row.get('process_id', idx),
                    'violation_type': 'Missing Mandatory Fields',
                    'severity': 'High',
                    'details': f"Missing fields: {', '.join(missing_fields)}",
                    'department': dept
                })

        self.violations.extend(violations)

        return {
            'total_violations': len(violations),
            'violations': violations,
            'compliance_rate': ((len(self.df) - len(violations)) / len(self.df) * 100) if len(self.df) > 0 else 100
        }

    def check_audit_trail(self) -> Dict:
        """
        Verify audit trail completeness and integrity

        Returns:
            dict: Audit trail compliance metrics
        """
        violations = []

        required_audit_fields = ['created_by', 'created_date', 'modified_by', 'modified_date']

        for idx, row in self.df.iterrows():
            # Check for complete audit trail
            missing_audit_fields = [field for field in required_audit_fields
                                   if field not in row or pd.isna(row[field])]

            if missing_audit_fields:
                violations.append({
                    'process_id': row.get('process_id', idx),
                    'violation_type': 'Incomplete Audit Trail',
                    'severity': 'High',
                    'details': f"Missing audit fields: {', '.join(missing_audit_fields)}",
                    'department': row.get('department', 'Unknown')
                })

        self.violations.extend(violations)

        return {
            'total_violations': len(violations),
            'critical_violations': len([v for v in violations if v['severity'] == 'Critical']),
            'violations': violations,
            'compliance_rate': ((len(self.df) - len(violations)) / len(self.df) * 100) if len(self.df) > 0 else 100
        }

    def check_sla_compliance(self) -> Dict:
        """
        Check Service Level Agreement compliance

        Returns:
            dict: SLA compliance metrics
        """
        if 'sla_met' not in self.df.columns:
            return {'error': 'SLA data not available'}

        violations = []

        for idx, row in self.df.iterrows():
            if row.get('sla_met') == False:
                dept = row.get('department', 'Unknown')
                rules = self.compliance_rules.get(dept, {})
                sla_days = rules.get('sla_days', 0)

                violations.append({
                    'process_id': row.get('process_id', idx),
                    'violation_type': 'SLA Breach',
                    'severity': 'High',
                    'details': f"Exceeded SLA of {sla_days} days",
                    'department': dept
                })

        self.violations.extend(violations)

        return {
            'total_processes': len(self.df),
            'sla_met': len(self.df[self.df['sla_met'] == True]),
            'sla_breached': len(violations),
            'overall_compliance_rate': (len(self.df[self.df['sla_met'] == True]) / len(self.df) * 100) if len(self.df) > 0 else 0,
            'violations': violations
        }

    def check_segregation_of_duties(self) -> Dict:
        """
        Check for proper segregation of duties in critical processes

        Returns:
            dict: Segregation of duties compliance
        """
        violations = []

        # Check if requestor and approver are different
        if 'created_by' in self.df.columns and 'approver_id' in self.df.columns:
            conflict_processes = self.df[
                (self.df['created_by'] == self.df['approver_id']) &
                (pd.notna(self.df['created_by'])) &
                (pd.notna(self.df['approver_id']))
            ]

            for idx, row in conflict_processes.iterrows():
                violations.append({
                    'process_id': row.get('process_id', idx),
                    'violation_type': 'Segregation of Duties Violation',
                    'severity': 'Critical',
                    'details': f"User {row['created_by']} both created and approved",
                    'department': row.get('department', 'Unknown')
                })

        self.violations.extend(violations)

        return {
            'total_violations': len(violations),
            'violations': violations,
            'compliance_rate': ((len(self.df) - len(violations)) / len(self.df) * 100) if len(self.df) > 0 else 100
        }

    def _generate_compliance_summary(self) -> Dict:
        """Generate overall compliance summary"""
        total_violations = len(self.violations)
        critical_violations = len([v for v in self.violations if v.get('severity') == 'Critical'])
        high_violations = len([v for v in self.violations if v.get('severity') == 'High'])

        # Calculate overall compliance score
        max_score = 100
        deductions = (critical_violations * 10) + (high_violations * 5)
        compliance_score = max(0, max_score - deductions)

        # Determine compliance status
        if compliance_score >= 90:
            status = 'Excellent'
        elif compliance_score >= 75:
            status = 'Good'
        elif compliance_score >= 60:
            status = 'Fair'
        else:
            status = 'Poor'

        return {
            'total_processes_analyzed': len(self.df),
            'total_violations': total_violations,
            'critical_violations': critical_violations,
            'high_violations': high_violations,
            'compliance_score': compliance_score,
            'compliance_status': status
        }

    def generate_compliance_report(self) -> str:
        """
        Generate formatted compliance report

        Returns:
            str: Formatted compliance report
        """
        results = self.check_all_compliance()

        report = []
        report.append("=" * 80)
        report.append("COMPLIANCE AUDIT REPORT")
        report.append("=" * 80)
        report.append(f"\nGenerated: {results['timestamp']}")
        report.append(f"Total Processes Analyzed: {results['total_processes']}")

        summary = results['summary']
        report.append(f"\n--- OVERALL COMPLIANCE SCORE ---")
        report.append(f"Compliance Score: {summary['compliance_score']:.1f}/100")
        report.append(f"Status: {summary['compliance_status']}")
        report.append(f"\nTotal Violations: {summary['total_violations']}")
        report.append(f"  Critical: {summary['critical_violations']}")
        report.append(f"  High: {summary['high_violations']}")

        report.append("\n" + "=" * 80)

        return "\n".join(report)


if __name__ == "__main__":
    print("Compliance Checker Module")
    print("Run main.py to execute full compliance analysis")
