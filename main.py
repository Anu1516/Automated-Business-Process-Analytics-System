"""
Main script for Automated Business Process Analytics System
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from src.process_analyzer import ProcessAnalyzer
from src.cycle_time_analyzer import CycleTimeAnalyzer
from src.compliance_checker import ComplianceChecker
from src.inefficiency_detector import InefficiencyDetector
from src.generate_sample_data import generate_process_data

def main():
    print("=" * 80)
    print("AUTOMATED BUSINESS PROCESS ANALYTICS SYSTEM")
    print("=" * 80)

    # Step 1: Generate sample data
    print("\n[1/5] Generating sample process data...")
    df = generate_process_data(n_processes=500)
    data_path = 'data/sample_process_data.csv'

    # Step 2: Process Analysis
    print("\n[2/5] Analyzing process efficiency...")
    analyzer = ProcessAnalyzer(data_path)
    analyzer.print_summary()

    # Step 3: Cycle Time Analysis
    print("\n[3/5] Analyzing cycle times...")
    cycle_analyzer = CycleTimeAnalyzer(data_path)
    cycle_analyzer.print_report()

    # Step 4: Compliance Check
    print("\n[4/5] Checking compliance...")
    compliance = ComplianceChecker(data_path)
    print(compliance.generate_compliance_report())

    # Step 5: Inefficiency Detection
    print("\n[5/5] Detecting inefficiencies...")
    inefficiency = InefficiencyDetector(data_path)

    print("\n--- BOTTLENECKS ---")
    for bottleneck in inefficiency.detect_bottlenecks()[:5]:
        print(f"  {bottleneck['step']}: {bottleneck['avg_time']:.1f} days ({bottleneck['impact']} impact)")

    print("\n--- AUTOMATION OPPORTUNITIES ---")
    for opp in inefficiency.identify_automation_opportunities()[:3]:
        print(f"  {opp['process_type']}: {opp['potential_savings_hours']:.0f} hours/year savings")

    print("\n--- RECOMMENDATIONS ---")
    for rec in inefficiency.generate_recommendations():
        print(f"  • {rec}")

    print("\n" + "=" * 80)
    print("Analysis complete!")

if __name__ == "__main__":
    main()
