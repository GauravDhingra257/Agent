#!/usr/bin/env python3
"""
Startup script for the Account Management Chatbot
"""

import os
import sys
import asyncio
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  .env file not found. Creating from template...")
        create_env_file()
    
    # Check AWS credentials
    from config import Config
    if not Config.AWS_ACCESS_KEY_ID or not Config.AWS_SECRET_ACCESS_KEY:
        print("❌ AWS credentials not set in environment variables")
        print("   Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in the .env file")
        return False
    
    print("✅ All requirements met!")
    return True

def create_env_file():
    """Create .env file from template"""
    env_content = """AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
ACCOUNT_SERVICE_BASE_URL=http://localhost:8000
PORT=8001
"""
    with open('.env', 'w') as f:
        f.write(env_content)
    print("📝 Created .env file. Please update it with your AWS credentials.")

async def test_swagger_connection():
    """Test connection to Swagger specification"""
    print("🔗 Testing Swagger connection...")
    
    try:
        from swagger_parser import SwaggerParser
        from config import Config
        
        # Try to load the Swagger spec
        parser = SwaggerParser(Config.ACCOUNT_SERVICE_BASE_URL + "/swagger.json")
        await parser.load_swagger_spec()
        
        operations = parser.get_all_operations()
        print(f"✅ Successfully loaded {len(operations)} API operations")
        
        # Show some example operations
        if operations:
            print("📋 Available operations:")
            for op in operations[:5]:  # Show first 5
                print(f"   • {op.operation_id}: {op.summary}")
            if len(operations) > 5:
                print(f"   ... and {len(operations) - 5} more")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to load Swagger specification: {str(e)}")
        print("   Make sure your account service is running and accessible")
        return False

async def test_bedrock_connection():
    """Test connection to AWS Bedrock"""
    print("🧠 Testing Bedrock connection...")
    
    try:
        from bedrock_client import BedrockClient
        from config import Config
        
        # Test Bedrock connection
        bedrock_client = BedrockClient(
            Config.AWS_ACCESS_KEY_ID,
            Config.AWS_SECRET_ACCESS_KEY,
            Config.AWS_REGION,
            Config.BEDROCK_MODEL_ID
        )
        
        if bedrock_client.test_connection():
            print("✅ Bedrock connection successful!")
            return True
        else:
            print("❌ Bedrock connection failed!")
            return False
            
    except Exception as e:
        print(f"❌ Failed to connect to Bedrock: {str(e)}")
        print("   Please check your AWS credentials and region")
        return False

def main():
    """Main startup function"""
    print("🚀 Starting Account Management Chatbot...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Test Swagger connection
    if not asyncio.run(test_swagger_connection()):
        print("\n⚠️  Warning: Could not connect to account service")
        print("   The chatbot will start but may not work properly")
        print("   Make sure your account service is running at the configured URL")
    
    # Test Bedrock connection
    if not asyncio.run(test_bedrock_connection()):
        print("\n❌ Failed to connect to AWS Bedrock")
        print("   Please check your AWS credentials and region")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🎉 Starting chatbot server...")
    print(f"🌐 Web interface will be available at: http://localhost:8001")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the server
    try:
        import uvicorn
        from config import Config
        uvicorn.run("main:app", host="0.0.0.0", port=Config.PORT, reload=True)
    except KeyboardInterrupt:
        print("\n👋 Chatbot stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error starting server: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
