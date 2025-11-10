# Somalia Dashboard - Complete Usage Guide

## 📋 Table of Contents
1. [Overview](#overview)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Dashboard](#running-the-dashboard)
5. [Understanding the Output](#understanding-the-output)
6. [Quality Checks Explained](#quality-checks-explained)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Usage](#advanced-usage)

---

## 🎯 Overview

The Somalia Data Quality Dashboard is an automated system that:
- **Extracts** data from ONA (Open Data Kit) platform
- **Analyzes** data quality issues in real-time
- **Reports** inconsistencies, duplications, and missing values
- **Flags** problematic interviews based on duration
- **Identifies** enumerators with data quality issues
- **Visualizes** trends and patterns interactively

---

## 💻 Installation

### Step 1: System Requirements
- Python 3.7 or higher
- Internet connection (for ONA API access)
- Modern web browser (Chrome, Firefox, Safari, or Edge)

### Step 2: Install Dependencies

Navigate to the `somalia_dashboard` folder and run:

```bash
pip install -r requirements.txt
```

Or if you get permission errors:

```bash
pip install -r requirements.txt --user
```

Required packages:
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical operations
- **plotly**: Interactive visualizations
- **requests**: API communication
- **python-dateutil**: Date/time handling

---

## ⚙️ Configuration

### 1. ONA API Setup

Edit `config.py` and add your credentials:

```python
# ONA API Configuration
ONA_API_TOKEN = "your_actual_token_here"  # Get from ONA settings
ONA_BASE_URL = "https://api.ona.io/api/v1"  # Usually doesn't change
FORM_ID = "123456"  # Your form ID from ONA
```

**How to get your ONA API Token:**
1. Log into ONA (ona.io)
2. Go to Settings → API Token
3. Copy your token
4. Paste it in config.py

**How to get your Form ID:**
1. Open your form in ONA
2. Look at the URL: `ona.io/[username]/[form_id]`
3. The number after your username is the Form ID

### 2. Quality Thresholds

Adjust these based on your data collection protocol:

```python
MIN_DURATION_MINUTES = 50   # Interviews shorter than this are flagged
MAX_DURATION_MINUTES = 120  # Interviews longer than this are flagged
COMPLETENESS_THRESHOLD = 0.95  # Target: 95% complete data
```

### 3. Districts Configuration

Add all districts where you're collecting data:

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

### 4. Required Fields

Define which fields must be present for complete records:

```python
REQUIRED_FIELDS = [
    "district",
    "enumerator_name",
    "start_time",
    "end_time",
    "respondent_consent"
]
```

---

## 🚀 Running the Dashboard

### Option 1: Using the Quick Start Script (Easiest)

```bash
./run.sh
```

Follow the prompts to choose between sample data or live data.

### Option 2: Manual Python Execution

**With sample data (for testing):**
```bash
python main.py
```

**With live ONA data:**
```bash
python main.py --live
```

### What Happens When You Run It?

1. **Data Extraction** (Step 1)
   - Connects to ONA API
   - Downloads all submissions
   - Converts to structured format

2. **Quality Checks** (Step 2)
   - Scans for duplicates
   - Checks interview durations
   - Analyzes missing values
   - Identifies incomplete records
   - Calculates completion rates

3. **Visualization** (Step 3)
   - Creates 6+ interactive charts
   - Generates detailed tables
   - Builds summary cards

4. **Save Dashboard** (Step 4)
   - Saves HTML file with timestamp
   - Located in `reports/` folder

---

## 📊 Understanding the Output

### Dashboard File
Location: `reports/somalia_dashboard_YYYYMMDD_HHMMSS.html`

### Console Output

```
============================================================
DASHBOARD SUMMARY
============================================================
📊 Total Records: 262
🎯 Quality Score: 64.5%
⚠️  Duplicates: 24
⏱️  Duration Issues: 49
❌ Incomplete: 20

============================================================
KEY FINDINGS
============================================================
✅ Best performing district: Kismayo (96.6%)
⚠️  Needs attention: Beledweyne (83.9%)

👥 Enumerators with most missing values:
   • Asli Ahmed: 19 missing values
   • Omar Ali: 17 missing values
   • Hassan Yusuf: 16 missing values
```

### Dashboard Components

#### 1. Summary Cards (Top of Page)
- **Total Records**: Count of all submissions
- **Quality Score**: 0-100% based on issues found
- **Duplicates**: Number of duplicate submissions
- **Duration Issues**: Count of interviews outside acceptable range
- **Incomplete**: Records missing required fields

#### 2. Daily Submission Trends
- Line chart showing submissions per day
- 3-day moving average (smooth trend line)
- Helps identify collection pace and anomalies

#### 3. Completion Rates by District
- Horizontal bar chart
- Color-coded: 🟢 Green (≥85%), 🟡 Yellow (70-84%), 🔴 Red (<70%)
- Shows which districts need attention

#### 4. Interview Duration Distribution
- Histogram showing duration spread
- Red dashed line at 50 min (minimum)
- Red dashed line at 120 min (maximum)
- Helps identify systematic timing issues

#### 5. Enumerator Performance
- Two charts side-by-side:
  - Submissions count per enumerator
  - Quality score per enumerator
- Identifies top and bottom performers

#### 6. Issues Breakdown
- Pie chart showing proportion of:
  - Duplicates
  - Duration issues
  - Incomplete records
- Quick overview of problem areas

#### 7. Missing Values Heatmap
- Grid showing enumerator vs. field
- Color intensity = severity
- Identifies systematic data collection problems

#### 8. Detailed Tables
- **Enumerators with Missing Values**: Names, counts, affected fields
- **Incomplete Submissions**: Details by enumerator
- **Duration Issues**: Specific flagged records

---

## 🔍 Quality Checks Explained

### 1. Duplicate Detection

**What it checks:**
- Same district + enumerator + start time

**Why it matters:**
- Duplicate submissions waste time
- Can skew analysis results
- May indicate submission errors

**Action items:**
- Review flagged records
- Delete duplicates from ONA
- Train enumerators on proper submission

### 2. Duration Monitoring

**What it checks:**
- Interviews < 50 minutes → Too short
- Interviews > 120 minutes → Too long

**Why it matters:**
- Too short → Data may be incomplete/rushed
- Too long → May indicate enumerator confusion
- Helps maintain data quality standards

**Action items:**
- Review flagged interviews
- Check data quality of short interviews
- Investigate long interviews for issues

### 3. Missing Values Analysis

**What it checks:**
- Counts missing values per field
- Groups by enumerator
- Calculates missing rate

**Why it matters:**
- High missing values reduce analysis power
- Identifies training needs
- Shows systematic data collection issues

**Action items:**
- Contact enumerators with high missing rates
- Provide additional training
- Check if certain questions are problematic

### 4. Incomplete Submissions

**What it checks:**
- Required fields presence
- End time recorded
- Consent documented

**Why it matters:**
- Incomplete data can't be analyzed
- May violate data collection protocols
- Reduces sample size

**Action items:**
- Follow up with enumerators
- Ensure they know which fields are required
- Check for technical issues preventing submission

### 5. Daily Trends

**What it checks:**
- Submissions per day
- Moving averages
- Collection pace

**Why it matters:**
- Helps track progress toward targets
- Identifies delays or bottlenecks
- Shows weekday vs. weekend patterns

**Action items:**
- Adjust field plans if pace is slow
- Investigate days with no submissions
- Celebrate high-performing days

### 6. Completion Rates by District

**What it checks:**
- Percentage of complete records per district
- Total vs. complete submissions

**Why it matters:**
- Shows geographic data quality variation
- Identifies districts needing support
- Helps allocate supervision resources

**Action items:**
- Provide extra support to low-performing districts
- Study high-performing districts for best practices
- Adjust targets if needed

---

## 🐛 Troubleshooting

### Problem: "Connection Error" or "API Error"

**Solutions:**
1. Check internet connection
2. Verify ONA_API_TOKEN in config.py
3. Confirm FORM_ID is correct
4. Test with sample data first: `python main.py`

### Problem: Dashboard is blank or missing charts

**Solutions:**
1. Check browser console (F12) for errors
2. Ensure all required fields exist in data
3. Try different browser
4. Check that Plotly CDN is accessible

### Problem: "ModuleNotFoundError"

**Solution:**
```bash
pip install -r requirements.txt --break-system-packages
```

### Problem: Wrong data displayed

**Solutions:**
1. Check config.py FORM_ID
2. Verify you're using correct API token
3. Confirm token has access to the form

### Problem: Very slow performance

**Solutions:**
1. Reduce data range (filter by date)
2. Use sample data for testing
3. Check internet speed
4. Close other applications

---

## 🎓 Advanced Usage

### Scheduling Automatic Updates

Create a cron job (Linux/Mac) to run daily:

```bash
0 6 * * * cd /path/to/somalia_dashboard && python main.py --live
```

This runs at 6 AM daily and generates a fresh dashboard.

### Filtering Data by Date

Edit `ona_extractor.py` to add date filtering:

```python
def fetch_submissions(self, start_date=None, end_date=None):
    url = f"{self.base_url}/data/{self.form_id}"
    if start_date:
        url += f"?query={{\"submission_date\":{{\"$gte\":\"{start_date}\"}}}}"
    # ... rest of code
```

### Customizing Quality Thresholds per District

Edit `quality_checker.py`:

```python
DISTRICT_THRESHOLDS = {
    "Mogadishu": {"min": 45, "max": 130},
    "Baidoa": {"min": 50, "max": 120},
    # ... etc
}
```

### Adding Email Alerts

Install: `pip install sendgrid`

Add to `main.py`:

```python
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

def send_alert(quality_score):
    if quality_score < 70:
        message = Mail(...)
        sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
        response = sg.send(message)
```

### Exporting to PDF

Install: `pip install pdfkit wkhtmltopdf`

Add to `main.py`:

```python
import pdfkit
pdfkit.from_file('reports/dashboard.html', 'reports/dashboard.pdf')
```

---

## 📞 Support & Resources

### Documentation
- ONA API Docs: https://api.ona.io/api/v1
- Plotly Docs: https://plotly.com/python/
- Pandas Docs: https://pandas.pydata.org/

### Common Issues
Check the README.md for detailed troubleshooting

### Updates
Pull latest version regularly for bug fixes and new features

---

**Last Updated:** November 2025  
**Version:** 1.0.0  
**Maintainer:** Somalia Data Quality Team
