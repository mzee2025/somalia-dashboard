"""
Somalia Data Collection Quality Dashboard
Main application file
"""

import sys
import os
from datetime import datetime

# Import our modules
from ona_extractor import ONADataExtractor
from quality_checker import DataQualityChecker
from visualizer import DashboardVisualizer
import config


def print_banner():
    """Print application banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║     🇸🇴  SOMALIA DATA QUALITY DASHBOARD  🇸🇴              ║
    ║                                                           ║
    ║     Real-time Data Collection Monitoring System           ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def generate_dashboard(use_sample_data=True):
    """Main function to generate the dashboard"""
    
    print_banner()
    print("\n⚙️  Initializing dashboard generation...\n")
    
    # Step 1: Extract data from ONA
    print("📊 STEP 1: Extracting data from ONA")
    print("-" * 60)
    
    extractor = ONADataExtractor(
        api_token=config.ONA_API_TOKEN,
        base_url=config.ONA_BASE_URL,
        form_id=config.FORM_ID
    )
    
    df = extractor.get_data(use_sample=use_sample_data)
    
    if df is None or df.empty:
        print("❌ Error: No data available. Exiting.")
        return None
    
    print(f"\n✅ Data extraction complete: {len(df)} records loaded\n")
    
    # Step 2: Run quality checks
    print("🔍 STEP 2: Running data quality checks")
    print("-" * 60)
    
    checker = DataQualityChecker(
        df=df,
        min_duration=config.MIN_DURATION_MINUTES,
        max_duration=config.MAX_DURATION_MINUTES
    )
    
    quality_report = checker.run_all_checks()
    
    # Step 3: Generate visualizations
    print("\n📈 STEP 3: Generating interactive visualizations")
    print("-" * 60)
    
    visualizer = DashboardVisualizer(quality_report, df)
    
    print("✓ Creating summary cards...")
    print("✓ Generating daily trends plot...")
    print("✓ Creating completion rate analysis...")
    print("✓ Building duration distribution chart...")
    print("✓ Analyzing enumerator performance...")
    print("✓ Creating issues breakdown...")
    print("✓ Generating missing values heatmap...")
    
    dashboard_html = visualizer.create_full_dashboard()
    
    # Step 4: Save dashboard
    print("\n💾 STEP 4: Saving dashboard")
    print("-" * 60)
    
    # Create reports directory if it doesn't exist
    reports_dir = config.OUTPUT_DIR
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = os.path.join(reports_dir, f'somalia_dashboard_{timestamp}.html')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(dashboard_html)
    
    print(f"✅ Dashboard saved: {output_file}")
    
    # Print summary statistics
    print("\n" + "="*60)
    print("DASHBOARD SUMMARY")
    print("="*60)
    
    summary = visualizer.create_summary_cards()
    print(f"📊 Total Records: {summary['total_records']:,}")
    print(f"🎯 Quality Score: {summary['quality_score']:.1f}%")
    print(f"⚠️  Duplicates: {summary['duplicates']}")
    print(f"⏱️  Duration Issues: {summary['duration_issues']}")
    print(f"❌ Incomplete: {summary['incomplete']}")
    
    print("\n" + "="*60)
    print("KEY FINDINGS")
    print("="*60)
    
    # Print key findings
    if quality_report.get('completion_by_district') is not None and not quality_report['completion_by_district'].empty:
        best_district = quality_report['completion_by_district'].iloc[0]
        worst_district = quality_report['completion_by_district'].iloc[-1]
        print(f"✅ Best performing district: {best_district['district']} ({best_district['completion_rate']:.1f}%)")
        print(f"⚠️  Needs attention: {worst_district['district']} ({worst_district['completion_rate']:.1f}%)")
    
    if quality_report.get('missing_values'):
        worst_enumerators = sorted(
            quality_report['missing_values'].items(),
            key=lambda x: x[1]['total_missing'],
            reverse=True
        )[:3]
        print("\n👥 Enumerators with most missing values:")
        for enum, data in worst_enumerators:
            print(f"   • {enum}: {data['total_missing']} missing values")
    
    print("\n" + "="*60)
    print("✨ Dashboard generation complete!")
    print("="*60)
    
    return output_file


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate Somalia Data Quality Dashboard')
    parser.add_argument('--live', action='store_true', 
                       help='Use live ONA data instead of sample data')
    
    args = parser.parse_args()
    
    use_sample = not args.live
    
    if use_sample:
        print("\n⚠️  Using SAMPLE DATA for demonstration")
        print("   To use live ONA data, run: python main.py --live\n")
    else:
        print("\n🔴 Using LIVE ONA data")
        print("   Make sure config.py has correct API credentials\n")
    
    output_file = generate_dashboard(use_sample_data=use_sample)
    
    if output_file:
        print(f"\n🎉 Open the dashboard in your browser:")
        print(f"   {os.path.abspath(output_file)}\n")


if __name__ == "__main__":
    main()
