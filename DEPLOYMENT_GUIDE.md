# 🌐 Live Dashboard Deployment Guide

This guide shows you how to deploy your Somalia Dashboard as a live, auto-updating web application.

## 🎯 Overview

The live dashboard:
- ✅ Runs 24/7 online
- ✅ Auto-updates every 5 minutes
- ✅ Accessible from any device with internet
- ✅ Shows real-time ONA data
- ✅ Has API endpoints for data access
- ✅ Free to host (on Render.com free tier)

---

## 🚀 Quick Deploy to Render.com (Recommended)

### Prerequisites
- GitHub account
- Render.com account (free)
- Your ONA credentials

### Step 1: Push to GitHub

```bash
cd somalia_dashboard

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Somalia Dashboard - Live Version"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/somalia-dashboard.git
git push -u origin main
```

### Step 2: Deploy on Render

1. **Go to Render.com**: https://render.com
2. **Sign up/Login** with your GitHub account
3. **Click "New +"** → **"Web Service"**
4. **Connect your repository**: `somalia-dashboard`
5. **Render auto-detects settings**:
   - Name: `somalia-dashboard`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
6. **Add Environment Variables**:
   - Click "Advanced"
   - Add: `ONA_API_TOKEN` = `9cbc65f1c34ff5a3623cdac41043b788014992c0`
   - Add: `FORM_ID` = `864832`
7. **Select Plan**: Free
8. **Click "Create Web Service"**

### Step 3: Wait for Deployment

- Initial deployment takes 2-3 minutes
- You'll see build logs in real-time
- When done, status changes to "Live" 🟢

### Step 4: Access Your Dashboard

Your dashboard will be at:
```
https://somalia-dashboard-xxxx.onrender.com
```

Share this URL with your team!

---

## 💻 Local Testing (Before Deployment)

### Install Dependencies

```bash
cd somalia_dashboard
pip install -r requirements.txt
```

### Update config.py

Make sure your ONA credentials are set:

```python
ONA_API_TOKEN = "9cbc65f1c34ff5a3623cdac41043b788014992c0"
FORM_ID = "864832"
```

### Run Locally

```bash
python app.py
```

Then open: http://localhost:5000

---

## 📡 API Endpoints

Once deployed, your dashboard provides these API endpoints:

### 1. Dashboard Status
```
GET https://your-dashboard.onrender.com/api/status
```

Returns:
```json
{
  "status": "active",
  "last_update": "2024-11-10T12:30:00",
  "total_records": 262,
  "quality_score": 85.3,
  "update_in_progress": false
}
```

### 2. Manual Update Trigger
```
GET https://your-dashboard.onrender.com/api/update
```

Forces an immediate data refresh from ONA.

### 3. Summary Statistics
```
GET https://your-dashboard.onrender.com/api/data/summary
```

Returns JSON with summary cards data.

### 4. District Data
```
GET https://your-dashboard.onrender.com/api/data/districts
```

Returns completion rates by district.

### 5. Enumerator Data
```
GET https://your-dashboard.onrender.com/api/data/enumerators
```

Returns performance data by enumerator.

---

## ⚙️ Configuration

### Auto-Update Frequency

Edit `app.py` line 162 to change update frequency:

```python
time.sleep(300)  # 300 seconds = 5 minutes
```

Change to:
- 600 = 10 minutes
- 1800 = 30 minutes
- 3600 = 1 hour

### Page Refresh Rate

Edit `app.py` line 91 to change browser refresh:

```python
'<meta http-equiv="refresh" content="300">'  # 300 seconds
```

---

## 🔒 Security Best Practices

### Use Environment Variables

Instead of hardcoding credentials in `config.py`, use environment variables:

**Update config.py:**
```python
import os

ONA_API_TOKEN = os.environ.get('ONA_API_TOKEN', 'your_token_here')
FORM_ID = os.environ.get('FORM_ID', '864832')
```

**On Render:**
- Environment variables are already set in deployment
- They're encrypted and secure

### Remove Credentials from Git

Create `.gitignore`:
```
config.py
*.pyc
__pycache__/
venv/
.env
```

Then create `config.example.py` as a template:
```python
ONA_API_TOKEN = "your_token_here"
FORM_ID = "your_form_id_here"
```

---

## 🆓 Free Tier Limitations

Render.com free tier includes:

✅ **Included:**
- 750 hours/month (enough for 24/7)
- Automatic HTTPS
- Auto-deploys from GitHub
- Environment variables
- 512MB RAM
- 0.1 CPU

⚠️ **Limitations:**
- Sleeps after 15 min of inactivity
- First request after sleep takes ~30 seconds
- No custom domain (on free tier)

**💡 Tip:** To prevent sleeping, set up a simple cron job to ping your dashboard every 10 minutes.

---

## 🔄 Continuous Deployment

### Automatic Updates

Once connected to GitHub, any push to `main` branch triggers auto-deployment:

```bash
# Make changes locally
git add .
git commit -m "Update dashboard"
git push

# Render automatically deploys the changes
```

### Manual Deploy

On Render dashboard:
1. Go to your service
2. Click "Manual Deploy"
3. Select "Deploy latest commit"

---

## 📊 Monitoring

### Render Dashboard

View on Render:
- **Events**: Deployment history
- **Logs**: Real-time application logs
- **Metrics**: CPU, Memory usage

### Application Logs

Check logs to see:
- Data update timestamps
- Number of records fetched
- Any errors or warnings

```
🔄 Updating dashboard data at 2024-11-10 12:30:00
✓ Successfully fetched 262 submissions from ONA
✅ Dashboard updated successfully: 262 records
```

---

## 🐛 Troubleshooting

### Dashboard Shows "Loading..."

**Cause:** Initial data fetch taking time  
**Solution:** Wait 30-60 seconds, page auto-refreshes

### "401 Authentication Error"

**Cause:** Invalid ONA credentials  
**Solution:** 
1. Check environment variables on Render
2. Verify token is correct
3. Check token hasn't expired

### Dashboard Not Updating

**Cause:** Auto-update thread might have crashed  
**Solution:** 
1. Restart the service on Render
2. Check logs for errors
3. Manually trigger update: `/api/update`

### Slow Performance

**Cause:** Free tier limitations or large dataset  
**Solution:**
1. Increase update interval (less frequent)
2. Filter data by date range
3. Upgrade to paid tier for better performance

---

## 📱 Mobile Access

The dashboard is mobile-responsive. Access from:
- Smartphones
- Tablets
- Any device with a browser

---

## 🔗 Integration Examples

### Slack Webhook

Get daily summaries in Slack:

```python
import requests

def send_to_slack(summary):
    webhook_url = "YOUR_SLACK_WEBHOOK"
    message = f"📊 Daily Quality Report\nScore: {summary['quality_score']}%"
    requests.post(webhook_url, json={"text": message})
```

### WhatsApp Notifications

Use Twilio API for WhatsApp alerts when quality drops below threshold.

### Email Reports

Schedule daily email reports with summary statistics.

---

## 🎓 Advanced: Custom Domain

To use your own domain (e.g., somalia-dashboard.yourorg.com):

1. **Upgrade to Render Pro** ($7/month)
2. **Add custom domain** in Render dashboard
3. **Update DNS records** with your domain provider
4. **Render handles HTTPS** automatically

---

## 📦 Alternative Deployment Options

### Heroku

Similar to Render, also has free tier:
```bash
heroku create somalia-dashboard
git push heroku main
```

### PythonAnywhere

Good for Python apps:
1. Upload code
2. Configure WSGI
3. Set environment variables

### DigitalOcean

More control, but requires server management:
- Deploy on App Platform
- Or use a Droplet with Nginx/Gunicorn

---

## ✅ Deployment Checklist

Before going live:

- [ ] Tested locally with `python app.py`
- [ ] Verified ONA connection works
- [ ] Updated config.py with correct credentials
- [ ] Pushed code to GitHub
- [ ] Created Render account
- [ ] Deployed web service on Render
- [ ] Added environment variables
- [ ] Tested live URL
- [ ] Verified auto-update works
- [ ] Shared URL with team
- [ ] Set up monitoring/alerts (optional)

---

## 🎉 You're Live!

Once deployed, your dashboard:
- Updates automatically every 5 minutes
- Shows real-time ONA data
- Accessible 24/7 from anywhere
- No maintenance required
- Free to run!

**Share your dashboard URL with your team and start monitoring data quality in real-time!**

---

**Need help? Check the logs on Render or contact your administrator.**

Version 1.0.0 | Live Dashboard | November 2025
