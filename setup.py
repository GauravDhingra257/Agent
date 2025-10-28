#!/usr/bin/env python3
"""
Setup script for the Account Management Chatbot
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Account Management Chatbot...")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Install requirements
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("❌ Failed to install dependencies")
        print("   Please run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        print("📝 Creating .env file...")
        env_content = """OPENAI_API_KEY=your_openai_api_key_here
ACCOUNT_SERVICE_BASE_URL=http://localhost:8000
PORT=8001
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env file")
        print("⚠️  Please update .env with your OpenAI API key before running the chatbot")
    else:
        print("✅ .env file already exists")
    
    # Create necessary directories
    os.makedirs('templates', exist_ok=True)
    print("✅ Created templates directory")
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Update your OpenAI API key in the .env file")
    print("2. Start the mock API server (optional): python mock_api_server.py")
    print("3. Start the chatbot: python start.py")
    print("\n📚 For more information, see README.md")
    print("=" * 60)

if __name__ == "__main__":
    main()
