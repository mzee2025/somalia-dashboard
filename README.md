# 🇸🇴 Somalia Data Collection Quality Dashboard

A comprehensive data quality monitoring system for field data collection in Somalia. This dashboard extracts data from ONA (Open Data Kit), performs extensive quality checks, and generates interactive visualizations to monitor data collection in real-time.

## 🎯 Features

### Data Quality Checks
- ✅ **Duplicate Detection**: Identifies duplicate submissions based on key fields
- ⏱️ **Duration Monitoring**: Flags interviews shorter than 50 minutes or longer than 120 minutes
- 📝 **Missing Values Analysis**: Tracks missing values by enumerator and field
- ❌ **Incomplete Submissions**: Identifies and reports incomplete records
- 📊 **Daily Trends**: Monitors submission patterns over time
- 🗺️ **District Analysis**: Completion rates and statistics by district

### Visualizations
- 📈 Interactive daily submission trends with moving averages
- 🏆 District-wise completion rate comparisons
- ⏰ Interview duration distribution histograms
- 👥 Enumerator performance scorecards
- 🥧 Quality issues breakdown
- 🔥 Missing values heatmap by enumerator and field

### Reports
- 🎯 Real-time quality score calculation
- 📋 Detailed tables for all issues
- 👤 Enumerator-specific performance metrics
- 🚨 Flagged records with enumerator attribution

## 📁 Project Structure

```
somalia_dashboard/
├── main.py                 # Main application entry point
├── config.py              # Configuration and settings
├── ona_extractor.py       # ONA API data extraction
├── quality_checker.py     # Data quality checking logic
├── visualizer.py          # Dashboard visualization generation
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── reports/              # Generated dashboard reports (created automatically)
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- pandas >= 1.3.0
- numpy >= 1.20.0
- plotly >= 5.0.0
- requests >= 2.25.0
- python-dateutil >= 2.8.0

### 2. Configure ONA Credentials

Edit `config.py` and add your ONA API credentials:

```python
ONA_API_TOKEN = "your_actual_api_token_here"
ONA_BASE_URL = "https://api.ona.io/api/v1"
FORM_ID = "your_form_id_here"
```

### 3. Run the Dashboard

**With sample data (for testing):**
```bash
python main.py
```

**With live ONA data:**
```bash
python main.py --live
```

### 4. View the Dashboard

The dashboard will be saved in the `reports/` directory with a timestamp:
```
reports/somalia_dashboard_YYYYMMDD_HHMMSS.html
```

Open this file in your web browser to view the interactive dashboard.

## ⚙️ Configuration

### Quality Thresholds

Adjust quality check parameters in `config.py`:

```python
MIN_DURATION_MINUTES = 50   # Minimum acceptable interview duration
MAX_DURATION_MINUTES = 120  # Maximum acceptable interview duration
COMPLETENESS_THRESHOLD = 0.95  # 95% completion rate target
```

### Districts to Monitor

Add or modify districts in `config.py`:

```python
DISTRICTS = [
    "Mogadishu",
    "Baidoa",
    "Kismayo",
    "Garowe",
    "Hargeisa",
    "Bossaso",
    "Galkayo",
    "Beledweyne"
]
```

### Required Fields

Define which fields must be complete:

```python
REQUIRED_FIELDS = [
    "district",
    "enumerator_name",
    "start_time",
    "end_time",
    "respondent_consent"
]
```

## 📊 Dashboard Components

### 1. Summary Cards
- Total records collected
- Overall quality score (0-100%)
- Number of duplicates
- Duration issues count
- Incomplete submissions count

### 2. Daily Submission Trends
- Line chart showing daily submission counts
- 3-day moving average overlay
- Hover tooltips for exact counts

### 3. Completion Rates by District
- Horizontal bar chart ranked by completion rate
- Color-coded: Green (≥85%), Yellow (70-84%), Red (<70%)
- Shows complete vs. total submissions

### 4. Duration Distribution
- Histogram of interview durations
- Vertical lines marking 50-min and 120-min thresholds
- Identifies outliers at a glance

### 5. Enumerator Performance
- Side-by-side comparison of submissions and quality scores
- Quality score considers missing values and incomplete records
- Color-coded performance indicators

### 6. Issues Breakdown
- Pie chart showing proportion of different issue types
- Quick overview of where to focus attention

### 7. Missing Values Heatmap
- Shows which enumerators have missing values in which fields
- Color intensity indicates severity
- Helps identify systematic data collection issues

### 8. Detailed Tables
- **Enumerators with Missing Values**: Top 10 enumerators with most missing data
- **Incomplete Submissions**: List of incomplete records by enumerator
- **Duration Issues**: Records flagged for duration problems

## 🔧 Customization

### Adding New Quality Checks

Edit `quality_checker.py` and add your check method:

```python
def check_custom_rule(self):
    """Your custom quality check"""
    # Implementation here
    self.quality_report['custom_check'] = results
    return results
```

Then call it in `run_all_checks()`:

```python
def run_all_checks(self):
    # ... existing checks ...
    self.check_custom_rule()
    return self.quality_report
```

### Adding New Visualizations

Edit `visualizer.py` and add your plot method:

```python
def plot_custom_chart(self):
    """Create custom visualization"""
    fig = go.Figure()
    # Add your plotting code
    return fig
```

Then add it to the dashboard in `_create_visualization_section()`.

### Modifying Styling

Edit the CSS in `visualizer.py` within the `_create_header()` method to customize colors, fonts, and layout.

## 🎨 Color Scheme

The dashboard uses a carefully selected color palette:

- **Primary**: #2E86AB (Blue)
- **Success**: #06A77D (Green)
- **Warning**: #F77F00 (Orange)
- **Danger**: #D62828 (Red)
- **Info**: #4ECDC4 (Cyan)
- **Secondary**: #95A3B3 (Gray)

## 📝 Data Format

### Expected ONA Data Fields

The system expects the following fields from ONA:

- `_id`: Unique submission ID
- `district`: District name
- `enumerator_name`: Name of data collector
- `start_time`: Interview start timestamp
- `end_time`: Interview end timestamp
- `respondent_consent`: Consent status
- `submission_date`: Date of submission
- Additional survey fields as needed

### Sample Data

When running with sample data (`python main.py`), the system generates realistic test data with:
- 250+ records
- 8 districts
- 8 enumerators
- Intentional quality issues for testing
- GPS coordinates
- Various submission dates

## 🔍 Quality Score Calculation

The overall quality score is calculated as:

```
Quality Score = 100 - (Issue Penalty / Total Records × 100)

Where Issue Penalty = Duplicates + Duration Issues + (Incomplete × 5)
```

Incomplete records are weighted more heavily as they represent more serious data quality issues.

## 🐛 Troubleshooting

### Connection Errors

If you get connection errors with ONA:
1. Check your internet connection
2. Verify your API token is correct
3. Ensure the form ID exists and you have access
4. Try using sample data first: `python main.py`

### Missing Visualizations

If some charts don't appear:
1. Check the browser console for JavaScript errors
2. Ensure all required data fields are present
3. Verify Plotly CDN is accessible

### Performance Issues

For large datasets (>10,000 records):
1. Consider filtering data by date range
2. Aggregate data before visualization
3. Implement pagination for tables

## 📈 Future Enhancements

Potential improvements:
- [ ] Real-time auto-refresh
- [ ] Email alerts for quality issues
- [ ] Export reports to PDF
- [ ] Historical trend analysis
- [ ] GPS validation and mapping
- [ ] Photo quality checks
- [ ] Audio duration verification
- [ ] Multi-language support
- [ ] User authentication
- [ ] Database integration

## 🤝 Support

For issues or questions:
1. Check the console output for error messages
2. Review the configuration in `config.py`
3. Test with sample data first
4. Check ONA API documentation

## 📄 License

This project is designed for data quality monitoring in Somalia field operations.

## 🙏 Acknowledgments

Built for real-time data quality assurance in humanitarian and development data collection operations in Somalia.

---

**Generated by**: Somalia Data Quality Monitoring System  
**Last Updated**: November 2025
