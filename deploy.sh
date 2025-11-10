#!/bin/bash

echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║    🇸🇴 SOMALIA DASHBOARD - LIVE DEPLOYMENT SETUP 🇸🇴        ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install git first."
    echo "   Visit: https://git-scm.com/downloads"
    exit 1
fi

echo "✅ Git found"
echo ""

# Check if user is in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: Please run this script from the somalia_dashboard directory"
    echo "   cd somalia_dashboard"
    echo "   ./deploy.sh"
    exit 1
fi

echo "📂 Current directory: $(pwd)"
echo ""

# Initialize git if needed
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    git branch -M main
    echo "✅ Git initialized"
else
    echo "✅ Git repository already exists"
fi

echo ""
echo "════════════════════════════════════════════════════════════"
echo "GITHUB SETUP"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "You need to:"
echo "1. Create a new repository on GitHub"
echo "2. Name it: somalia-dashboard"
echo "3. Keep it private or public (your choice)"
echo "4. DO NOT initialize with README, .gitignore, or license"
echo ""
echo "Go to: https://github.com/new"
echo ""
read -p "Have you created the GitHub repository? (yes/no): " created

if [ "$created" != "yes" ] && [ "$created" != "y" ]; then
    echo ""
    echo "❌ Please create the GitHub repository first, then run this script again"
    exit 1
fi

echo ""
read -p "Enter your GitHub username: " github_user
read -p "Enter your repository name (default: somalia-dashboard): " repo_name
repo_name=${repo_name:-somalia-dashboard}

echo ""
echo "📤 Adding files to git..."

# Add all files
git add .

# Commit
git commit -m "Initial commit: Somalia Dashboard Live Version" 2>/dev/null || echo "No changes to commit or already committed"

# Add remote
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/$github_user/$repo_name.git"

echo ""
echo "🚀 Pushing to GitHub..."
echo ""
echo "You will be prompted for your GitHub credentials:"
echo "  Username: $github_user"
echo "  Password: Use your Personal Access Token (NOT your password)"
echo ""
echo "If you don't have a token, create one at:"
echo "https://github.com/settings/tokens"
echo ""

# Push to GitHub
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Code pushed to GitHub successfully!"
    echo ""
    echo "════════════════════════════════════════════════════════════"
    echo "NEXT STEPS: DEPLOY TO RENDER"
    echo "════════════════════════════════════════════════════════════"
    echo ""
    echo "1. Go to: https://render.com"
    echo ""
    echo "2. Sign up/Login with GitHub"
    echo ""
    echo "3. Click 'New +' → 'Web Service'"
    echo ""
    echo "4. Find and connect: $github_user/$repo_name"
    echo ""
    echo "5. Render will auto-fill settings:"
    echo "   ✓ Name: somalia-dashboard"
    echo "   ✓ Environment: Python 3"
    echo "   ✓ Build: pip install -r requirements.txt"
    echo "   ✓ Start: gunicorn app:app"
    echo ""
    echo "6. Add Environment Variables (IMPORTANT!):"
    echo "   Click 'Advanced' → 'Add Environment Variable'"
    echo "   "
    echo "   Variable 1:"
    echo "   Key:   ONA_API_TOKEN"
    echo "   Value: 9cbc65f1c34ff5a3623cdac41043b788014992c0"
    echo "   "
    echo "   Variable 2:"
    echo "   Key:   FORM_ID"
    echo "   Value: 864832"
    echo ""
    echo "7. Select Plan: Free"
    echo ""
    echo "8. Click 'Create Web Service'"
    echo ""
    echo "9. Wait 2-3 minutes for deployment"
    echo ""
    echo "10. Your dashboard will be live at:"
    echo "    https://somalia-dashboard-xxxx.onrender.com"
    echo ""
    echo "════════════════════════════════════════════════════════════"
    echo ""
    echo "📖 For detailed instructions, see: DEPLOYMENT_GUIDE.md"
    echo ""
    echo "🎉 Your dashboard will auto-update every 5 minutes!"
    echo ""
else
    echo ""
    echo "❌ Failed to push to GitHub"
    echo ""
    echo "Common issues:"
    echo "1. Wrong credentials - use Personal Access Token, not password"
    echo "2. Repository doesn't exist - create it on GitHub first"
    echo "3. Repository URL is wrong - check username and repo name"
    echo ""
    echo "Try again with correct credentials"
    echo ""
fi
