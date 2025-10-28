#!/usr/bin/env python3
"""
Comprehensive Demo - Shows all the smart planning and API selection capabilities
"""

import asyncio
import json
from swagger_parser import SwaggerParser
from smart_planner import SmartPlanner, OperationType
from llm_agent import LLMAgent
from api_client import APIClient
from config import Config

async def run_comprehensive_demo():
    """Run a comprehensive demo of all features"""
    print("🚀 Comprehensive Account Management Chatbot Demo")
    print("=" * 70)
    
    try:
        # Initialize components
        print("🔄 Initializing components...")
        
        # Load Swagger specification
        swagger_parser = SwaggerParser("sample_swagger.json")
        await swagger_parser.load_swagger_spec()
        
        # Initialize smart planner
        planner = SmartPlanner(swagger_parser)
        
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
        
        print(f"✅ Initialized successfully!")
        print(f"📡 Available operations: {len(swagger_parser.get_all_operations())}")
        
        # Demo scenarios
        demo_scenarios = [
            {
                "title": "🎯 Simple User Creation",
                "request": "I want to create a new user account",
                "description": "Shows basic intent recognition and parameter collection"
            },
            {
                "title": "🔍 Account Balance Check",
                "request": "What's the balance of account acc_1?",
                "description": "Demonstrates direct API selection and execution"
            },
            {
                "title": "📋 Complex Multi-Step Operation",
                "request": "I need to create a user and then create a checking account for them",
                "description": "Shows step breakdown and dependency management"
            },
            {
                "title": "🤔 Ambiguous Request",
                "request": "I want to manage my account",
                "description": "Demonstrates clarification and plan generation"
            },
            {
                "title": "📊 Planning Request",
                "request": "What steps do I need to transfer money between accounts?",
                "description": "Shows detailed planning without execution"
            }
        ]
        
        print("\n🎭 Running Demo Scenarios:")
        print("=" * 70)
        
        for i, scenario in enumerate(demo_scenarios, 1):
            print(f"\n📝 **Scenario {i}: {scenario['title']}**")
            print(f"📋 Description: {scenario['description']}")
            print(f"💬 Request: \"{scenario['request']}\"")
            print("-" * 50)
            
            # Step 1: Smart Planning Analysis
            print("🧠 **Step 1: Smart Planning Analysis**")
            plan = planner.analyze_request(scenario['request'])
            print(f"• Intent: {plan.user_intent}")
            print(f"• Operation Type: {plan.operation_type.value}")
            print(f"• Total Steps: {plan.total_steps}")
            print(f"• Risk Level: {plan.risk_level}")
            print(f"• Requires User Input: {'Yes' if plan.requires_user_input else 'No'}")
            
            if plan.missing_information:
                print(f"• Missing Information: {', '.join(plan.missing_information)}")
            
            # Step 2: Show Detailed Plan
            print(f"\n📋 **Step 2: Detailed Execution Plan**")
            formatted_plan = planner.format_plan_for_user(plan)
            print(formatted_plan)
            
            # Step 3: Simulate Chatbot Response
            print(f"\n🤖 **Step 3: Chatbot Response Simulation**")
            try:
                # This would normally call the LLM, but for demo we'll simulate
                if "plan" in scenario['request'].lower() or "steps" in scenario['request'].lower():
                    response = "I'll show you the detailed execution plan for that operation."
                elif plan.requires_user_input:
                    response = f"I need some additional information to help you with that. Specifically, I need: {', '.join(plan.missing_information)}"
                else:
                    response = f"I can help you with that! I'll execute the {plan.operation_type.value} operation in {plan.total_steps} steps."
                
                print(f"Bot: {response}")
                
                # Show what the actual API call would look like
                if plan.steps and not plan.requires_user_input:
                    api_step = next((s for s in plan.steps if s.operation_id != "collect_parameters" and s.operation_id != "validate_data" and s.operation_id != "format_response"), None)
                    if api_step:
                        print(f"\n🔧 **API Call Details:**")
                        print(f"• Operation: {api_step.operation_id}")
                        print(f"• Method: {api_step.description}")
                        print(f"• Required Parameters: {', '.join(api_step.required_params)}")
                        print(f"• Optional Parameters: {', '.join(api_step.optional_params)}")
            
            except Exception as e:
                print(f"❌ Error in simulation: {str(e)}")
            
            print("\n" + "=" * 70)
            
            # Small delay between scenarios
            await asyncio.sleep(1)
        
        print("\n🎉 **Comprehensive Demo Completed!**")
        print("\n💡 **Key Features Demonstrated:**")
        print("✅ Intelligent intent recognition")
        print("✅ Automatic API operation selection")
        print("✅ Step-by-step breakdown")
        print("✅ Risk assessment and time estimation")
        print("✅ Missing information identification")
        print("✅ Dependency mapping")
        print("✅ Multi-step operation planning")
        print("✅ Error handling and validation")
        
        print("\n🚀 **To run the full chatbot:**")
        print("1. Start mock server: python mock_api_server.py")
        print("2. Start chatbot: python start.py")
        print("3. Open browser: http://localhost:8001")
        print("4. Try the demo scenarios in the web interface!")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("\n🔧 Make sure to:")
        print("   1. Set your AWS credentials in .env file")
        print("   2. Install dependencies: pip install -r requirements.txt")
        print("   3. Have the sample_swagger.json file in the current directory")

def show_technical_details():
    """Show technical implementation details"""
    print("\n🔧 **Technical Implementation Details**")
    print("=" * 50)
    
    print("\n📊 **Smart Planning Algorithm:**")
    print("1. **Intent Recognition**: Uses regex patterns to identify operation types")
    print("2. **Entity Extraction**: Extracts parameters from natural language")
    print("3. **Operation Matching**: Scores operations based on relevance")
    print("4. **Plan Generation**: Creates step-by-step execution plans")
    print("5. **Risk Assessment**: Evaluates operation complexity and risk")
    print("6. **Dependency Mapping**: Identifies step dependencies")
    
    print("\n🧠 **LLM Integration:**")
    print("• Uses OpenAI's function calling capabilities")
    print("• Converts Swagger operations to function definitions")
    print("• Maintains conversation context")
    print("• Provides intelligent parameter collection")
    print("• Handles complex multi-step operations")
    
    print("\n🔌 **API Integration:**")
    print("• Supports all HTTP methods (GET, POST, PUT, DELETE, PATCH)")
    print("• Handles path parameters, query parameters, and request bodies")
    print("• Provides comprehensive error handling")
    print("• Validates parameters before API calls")
    print("• Formats responses for user display")
    
    print("\n🎨 **User Interface:**")
    print("• Modern, responsive chat interface")
    print("• Real-time plan visualization")
    print("• Progress tracking and status indicators")
    print("• Error handling and user feedback")
    print("• Mobile-friendly design")

def main():
    """Main demo function"""
    print("🚀 Account Management Chatbot - Comprehensive Demo")
    print("Choose an option:")
    print("1. Run comprehensive demo")
    print("2. Show technical details")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        asyncio.run(run_comprehensive_demo())
    elif choice == "2":
        show_technical_details()
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please run the script again.")

if __name__ == "__main__":
    main()
