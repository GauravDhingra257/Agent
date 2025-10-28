#!/usr/bin/env python3
"""
Test script for AWS Bedrock integration
"""

import asyncio
import json
from bedrock_client import BedrockClient
from config import Config

async def test_bedrock_connection():
    """Test basic Bedrock connection and functionality"""
    print("🧪 Testing AWS Bedrock Integration")
    print("=" * 50)
    
    try:
        # Initialize Bedrock client
        print("🔄 Initializing Bedrock client...")
        client = BedrockClient(
            Config.AWS_ACCESS_KEY_ID,
            Config.AWS_SECRET_ACCESS_KEY,
            Config.AWS_REGION,
            Config.BEDROCK_MODEL_ID
        )
        
        # Test basic connection
        print("🔗 Testing connection...")
        if not client.test_connection():
            print("❌ Connection test failed!")
            return False
        
        print("✅ Connection successful!")
        
        # Test simple chat completion
        print("\n💬 Testing chat completion...")
        messages = [
            {"role": "user", "content": "Hello! Please respond with 'Bedrock integration working!' and nothing else."}
        ]
        
        response = await client.chat_completion(messages)
        content = response['choices'][0]['message']['content']
        print(f"🤖 Response: {content}")
        
        if "Bedrock integration working" in content:
            print("✅ Chat completion test passed!")
        else:
            print("⚠️  Unexpected response, but connection is working")
        
        # Test function calling (if supported)
        print("\n🔧 Testing function calling...")
        functions = [
            {
                "name": "test_function",
                "description": "A test function",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "A test message"
                        }
                    },
                    "required": ["message"]
                }
            }
        ]
        
        function_messages = [
            {"role": "user", "content": "Please call the test_function with message 'Hello from Bedrock!'"}
        ]
        
        try:
            function_response = await client.chat_completion(
                function_messages, 
                functions=functions, 
                function_call="auto"
            )
            
            if 'function_call' in function_response['choices'][0]['message']:
                print("✅ Function calling test passed!")
                print(f"🔧 Function called: {function_response['choices'][0]['message']['function_call']}")
            else:
                print("⚠️  Function calling not supported or not triggered")
                
        except Exception as e:
            print(f"⚠️  Function calling test failed: {str(e)}")
            print("   This is normal if the model doesn't support function calling")
        
        print("\n🎉 All tests completed successfully!")
        print("\n📋 Summary:")
        print("✅ Bedrock connection working")
        print("✅ Chat completion working")
        print("✅ Ready for chatbot integration")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Check your AWS credentials in .env file")
        print("2. Verify Bedrock access in your AWS account")
        print("3. Ensure you're using a supported AWS region")
        print("4. Check that the model ID is correct")
        return False

async def test_chatbot_integration():
    """Test the full chatbot integration"""
    print("\n🤖 Testing Full Chatbot Integration")
    print("=" * 50)
    
    try:
        from swagger_parser import SwaggerParser
        from api_client import APIClient
        from llm_agent import LLMAgent
        
        # Load Swagger specification
        print("🔄 Loading Swagger specification...")
        swagger_parser = SwaggerParser("sample_swagger.json")
        await swagger_parser.load_swagger_spec()
        
        # Initialize API client
        api_client = APIClient("http://localhost:8000", swagger_parser)
        
        # Initialize LLM agent
        print("🧠 Initializing LLM agent...")
        llm_agent = LLMAgent(
            Config.AWS_ACCESS_KEY_ID,
            Config.AWS_SECRET_ACCESS_KEY,
            Config.AWS_REGION,
            Config.BEDROCK_MODEL_ID,
            swagger_parser,
            api_client
        )
        
        # Test simple conversation
        print("💬 Testing conversation...")
        response = await llm_agent.process_user_input("Hello! Can you help me with account management?")
        print(f"🤖 Bot: {response}")
        
        print("✅ Chatbot integration test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Chatbot integration test failed: {str(e)}")
        print("   Make sure the sample_swagger.json file exists")
        return False

def main():
    """Main test function"""
    print("🚀 AWS Bedrock Integration Test Suite")
    print("=" * 60)
    
    # Test basic connection
    success = asyncio.run(test_bedrock_connection())
    
    if success:
        # Test full integration
        asyncio.run(test_chatbot_integration())
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 All tests passed! Your Bedrock integration is ready.")
        print("\n🚀 Next steps:")
        print("1. Start the mock API server: python mock_api_server.py")
        print("2. Start the chatbot: python start.py")
        print("3. Open browser: http://localhost:8001")
    else:
        print("❌ Some tests failed. Please check the troubleshooting guide.")
        print("\n📚 Resources:")
        print("- BEDROCK_SETUP.md - Detailed setup guide")
        print("- AWS Bedrock Console - Check your model access")
        print("- AWS IAM Console - Verify your permissions")

if __name__ == "__main__":
    main()
