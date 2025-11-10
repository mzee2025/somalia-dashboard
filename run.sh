#!/bin/bash
# Somalia Dashboard Quick Start Script

echo "🇸🇴 Somalia Data Quality Dashboard - Quick Start"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Install requirements
echo "📦 Installing required packages..."
pip3 install -r requirements.txt --break-system-packages -q

if [ $? -eq 0 ]; then
    echo "✅ Packages installed successfully"
else
    echo "⚠️  Some packages may already be installed"
fi

echo ""
echo "🚀 Choose an option:"
echo "   1. Run with sample data (for testing)"
echo "   2. Run with live ONA data"
echo ""
read -p "Enter your choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    echo ""
    echo "🔄 Generating dashboard with sample data..."
    python3 main.py
elif [ "$choice" = "2" ]; then
    echo ""
    echo "⚠️  Make sure you've configured your ONA credentials in config.py"
    read -p "Have you configured config.py? (yes/no): " configured
    
    if [ "$configured" = "yes" ] || [ "$configured" = "y" ]; then
        echo ""
        echo "🔄 Generating dashboard with live ONA data..."
        python3 main.py --live
    else
        echo ""
        echo "❌ Please configure config.py first:"
        echo "   - Add your ONA_API_TOKEN"
        echo "   - Add your FORM_ID"
        echo "   Then run this script again."
        exit 1
    fi
else
    echo "❌ Invalid choice. Please run the script again."
    exit 1
fi

# Check if dashboard was generated
if [ $? -eq 0 ]; then
    echo ""
    echo "✨ Dashboard generated successfully!"
    echo ""
    echo "📂 Find your dashboard in: reports/"
    echo "🌐 Open the HTML file in your web browser to view it"
    echo ""
    
    # Try to find and display the latest dashboard
    latest_dashboard=$(ls -t reports/somalia_dashboard_*.html 2>/dev/null | head -1)
    if [ ! -z "$latest_dashboard" ]; then
        echo "📄 Latest dashboard: $latest_dashboard"
        
        # Try to open in browser (works on macOS and some Linux systems)
        if command -v open &> /dev/null; then
            open "$latest_dashboard"
        elif command -v xdg-open &> /dev/null; then
            xdg-open "$latest_dashboard"
        fi
    fi
else
    echo ""
    echo "❌ Error generating dashboard. Check the error messages above."
    exit 1
fi
