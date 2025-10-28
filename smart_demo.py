#!/usr/bin/env python3
"""
Smart Planning Demo - Shows the chatbot's intelligent API selection and step breakdown capabilities
"""

import asyncio
import json
from swagger_parser import SwaggerParser
from smart_planner import SmartPlanner, OperationType

async def demo_smart_planning():
    """Demonstrate the smart planning capabilities"""
    print("🧠 Smart Planning Demo - Account Management Chatbot")
    print("=" * 60)
    
    try:
        # Load Swagger specification
        print("🔄 Loading Swagger specification...")
        swagger_parser = SwaggerParser("sample_swagger.json")
        await swagger_parser.load_swagger_spec()
        
        # Initialize smart planner
        planner = SmartPlanner(swagger_parser)
        print(f"✅ Loaded {len(swagger_parser.get_all_operations())} API operations")
        
        # Demo requests
        demo_requests = [
            "I want to create a new user account",
            "Show me the balance of account acc_1",
            "Create a checking account for user john@example.com",
            "I need to update user information",
            "Delete account acc_2",
            "What steps do I need to create a user and then create an account for them?",
            "How do I transfer money between accounts?",
            "I want to see all users and their account balances"
        ]
        
        print("\n🎭 Smart Planning Analysis:")
        print("-" * 60)
        
        for i, request in enumerate(demo_requests, 1):
            print(f"\n📝 **Request {i}:** {request}")
            print("-" * 40)
            
            # Analyze the request
            plan = planner.analyze_request(request)
            
            # Show the formatted plan
            formatted_plan = planner.format_plan_for_user(plan)
            print(formatted_plan)
            
            # Show detailed analysis
            print(f"\n🔍 **Detailed Analysis:**")
            print(f"• Intent: {plan.user_intent}")
            print(f"• Operation Type: {plan.operation_type.value}")
            print(f"• Confidence: {'High' if plan.total_steps > 0 else 'Low'}")
            print(f"• Risk Level: {plan.risk_level.title()}")
            print(f"• Requires User Input: {'Yes' if plan.requires_user_input else 'No'}")
            
            if plan.missing_information:
                print(f"• Missing Info: {', '.join(plan.missing_information)}")
            
            print("\n" + "="*60)
            
            # Small delay between analyses
            await asyncio.sleep(0.5)
        
        print("\n🎉 Smart Planning Demo Completed!")
        print("\n💡 Key Features Demonstrated:")
        print("• Intelligent intent recognition")
        print("• Automatic API operation selection")
        print("• Step-by-step breakdown")
        print("• Risk assessment")
        print("• Missing information identification")
        print("• Time estimation")
        print("• Dependency mapping")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("\n🔧 Make sure to:")
        print("   1. Have the sample_swagger.json file in the current directory")
        print("   2. Install dependencies: pip install -r requirements.txt")

def show_operation_analysis():
    """Show detailed analysis of available operations"""
    print("\n📊 **Operation Analysis**")
    print("-" * 30)
    
    try:
        with open("sample_swagger.json", "r") as f:
            swagger_spec = json.load(f)
        
        paths = swagger_spec.get("paths", {})
        operation_types = {}
        
        for path, methods in paths.items():
            for method, operation in methods.items():
                if method.lower() in ["get", "post", "put", "delete", "patch"]:
                    op_id = operation.get("operationId", f"{method}_{path}")
                    summary = operation.get("summary", "No description")
                    
                    # Categorize by operation type
                    if "create" in op_id.lower() or method.lower() == "post":
                        op_type = "CREATE"
                    elif "update" in op_id.lower() or method.lower() == "put":
                        op_type = "UPDATE"
                    elif "delete" in op_id.lower() or method.lower() == "delete":
                        op_type = "DELETE"
                    elif "get" in op_id.lower() or method.lower() == "get":
                        op_type = "READ"
                    else:
                        op_type = "OTHER"
                    
                    if op_type not in operation_types:
                        operation_types[op_type] = []
                    
                    operation_types[op_type].append({
                        "id": op_id,
                        "method": method.upper(),
                        "path": path,
                        "summary": summary
                    })
        
        for op_type, operations in operation_types.items():
            print(f"\n🔹 **{op_type} Operations ({len(operations)}):**")
            for op in operations:
                print(f"   • {op['method']} {op['path']}")
                print(f"     → {op['id']}: {op['summary']}")
        
    except Exception as e:
        print(f"❌ Could not analyze operations: {str(e)}")

async def interactive_demo():
    """Interactive demo where user can input requests"""
    print("\n🎮 **Interactive Smart Planning Demo**")
    print("Type 'quit' to exit, 'help' for commands")
    print("-" * 50)
    
    try:
        # Load Swagger specification
        swagger_parser = SwaggerParser("sample_swagger.json")
        await swagger_parser.load_swagger_spec()
        planner = SmartPlanner(swagger_parser)
        
        while True:
            user_input = input("\n💬 Enter your request: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            elif user_input.lower() == 'help':
                print("\n📋 Available commands:")
                print("• Type any account management request")
                print("• 'quit' or 'exit' to stop")
                print("• 'help' to show this message")
                continue
            elif not user_input:
                continue
            
            # Analyze the request
            plan = planner.analyze_request(user_input)
            formatted_plan = planner.format_plan_for_user(plan)
            print(f"\n{formatted_plan}")
    
    except Exception as e:
        print(f"❌ Interactive demo failed: {str(e)}")

def main():
    """Main demo function"""
    print("🚀 Smart Planning Demo for Account Management Chatbot")
    print("Choose an option:")
    print("1. Run full smart planning demo")
    print("2. Show operation analysis")
    print("3. Interactive demo")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        asyncio.run(demo_smart_planning())
    elif choice == "2":
        show_operation_analysis()
    elif choice == "3":
        asyncio.run(interactive_demo())
    elif choice == "4":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please run the script again.")

if __name__ == "__main__":
    main()
