#!/usr/bin/env python3
"""
Demo script showing how to use the Account Management Chatbot
"""

import asyncio
import json
from swagger_parser import SwaggerParser
from api_client import APIClient
from llm_agent import LLMAgent
from config import Config

async def demo_chatbot():
    """Demonstrate the chatbot functionality"""
    print("🤖 Account Management Chatbot Demo")
    print("=" * 50)
    
    try:
        # Initialize components
        print("🔄 Initializing chatbot components...")
        
        # Load Swagger specification
        swagger_parser = SwaggerParser("sample_swagger.json")
        await swagger_parser.load_swagger_spec()
        
        # Initialize API client (using mock server)
        api_client = APIClient("http://localhost:8000", swagger_parser)
        
        # Initialize LLM agent
        llm_agent = LLMAgent(
            Config.AWS_ACCESS_KEY_ID, 
            Config.AWS_SECRET_ACCESS_KEY, 
            Config.AWS_REGION, 
            Config.BEDROCK_MODEL_ID, 
            swagger_parser, 
            api_client
        )
        
        print("✅ Chatbot initialized successfully!")
        print(f"📡 Available operations: {len(swagger_parser.get_all_operations())}")
        
        # Demo conversations
        demo_conversations = [
            "Hello! I want to create a new user account",
            "Create a user with email john@example.com and name John Doe",
            "Show me all users",
            "What's the balance of account acc_1?",
            "Create a new checking account for user_1",
            "Thank you!"
        ]
        
        print("\n🎭 Starting demo conversations...")
        print("-" * 50)
        
        for i, message in enumerate(demo_conversations, 1):
            print(f"\n👤 User: {message}")
            
            try:
                response = await llm_agent.process_user_input(message)
                print(f"🤖 Bot: {response}")
            except Exception as e:
                print(f"❌ Error: {str(e)}")
            
            # Small delay between messages
            await asyncio.sleep(1)
        
        print("\n" + "=" * 50)
        print("🎉 Demo completed!")
        print("\n💡 To run the full chatbot:")
        print("   1. Start mock server: python mock_api_server.py")
        print("   2. Start chatbot: python start.py")
        print("   3. Open browser: http://localhost:8001")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("\n🔧 Make sure to:")
        print("   1. Set your AWS credentials in .env file")
        print("   2. Install dependencies: pip install -r requirements.txt")

def show_available_operations():
    """Show available API operations"""
    print("\n📋 Available API Operations:")
    print("-" * 30)
    
    try:
        with open("sample_swagger.json", "r") as f:
            swagger_spec = json.load(f)
        
        paths = swagger_spec.get("paths", {})
        for path, methods in paths.items():
            for method, operation in methods.items():
                if method.lower() in ["get", "post", "put", "delete", "patch"]:
                    op_id = operation.get("operationId", f"{method}_{path}")
                    summary = operation.get("summary", "No description")
                    print(f"  {method.upper()} {path}")
                    print(f"    → {op_id}: {summary}")
                    print()
    
    except Exception as e:
        print(f"❌ Could not load operations: {str(e)}")

if __name__ == "__main__":
    print("🚀 Account Management Chatbot Demo")
    print("Choose an option:")
    print("1. Run interactive demo")
    print("2. Show available operations")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        asyncio.run(demo_chatbot())
    elif choice == "2":
        show_available_operations()
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please run the script again.")
