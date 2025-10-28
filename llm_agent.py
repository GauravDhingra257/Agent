import json
import asyncio
from typing import Dict, List, Any, Optional
from swagger_parser import SwaggerParser, Operation
from api_client import APIClient
from bedrock_client import BedrockClient
from utils import (
    validate_user_data, validate_account_data, format_api_response,
    sanitize_input, extract_parameters_from_text, create_parameter_prompt,
    ValidationError, APIError
)
from smart_planner import SmartPlanner, Plan

class LLMAgent:
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, 
                 aws_region: str, model_id: str, swagger_parser: SwaggerParser, api_client: APIClient):
        self.bedrock_client = BedrockClient(aws_access_key_id, aws_secret_access_key, aws_region, model_id)
        self.swagger_parser = swagger_parser
        self.api_client = api_client
        self.conversation_history = []
        self.collected_data = {}
        self.smart_planner = SmartPlanner(swagger_parser)
        self.current_plan = None
    
    def _create_function_definitions(self) -> List[Dict[str, Any]]:
        """Create OpenAI function definitions from Swagger operations"""
        functions = []
        
        for operation in self.swagger_parser.get_all_operations():
            # Create parameters schema
            properties = {}
            required = []
            
            for param in operation.parameters:
                param_schema = {
                    "type": param.type_,
                    "description": param.description
                }
                
                if param.schema_:
                    param_schema.update(param.schema_)
                
                properties[param.name] = param_schema
                
                if param.required:
                    required.append(param.name)
            
            # Add request body if present
            if operation.request_body:
                properties["request_body"] = {
                    "type": "object",
                    "description": "Request body data"
                }
            
            function_def = {
                "name": operation.operation_id,
                "description": f"{operation.summary}. {operation.description}",
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
            functions.append(function_def)
        
        return functions
    
    async def process_user_input(self, user_input: str) -> str:
        """Process user input and return appropriate response"""
        # Sanitize input
        sanitized_input = sanitize_input(user_input)
        self.conversation_history.append({"role": "user", "content": sanitized_input})
        
        # First, create a smart plan for the user's request
        plan = self.smart_planner.analyze_request(sanitized_input)
        self.current_plan = plan
        
        # If this is a planning request, show the plan
        if any(keyword in sanitized_input.lower() for keyword in ["plan", "steps", "breakdown", "how", "what do you need"]):
            return self.smart_planner.format_plan_for_user(plan)
        
        # Get available functions
        functions = self._create_function_definitions()
        
        # Create system message with smart planning context
        plan_context = ""
        if self.current_plan and self.current_plan.steps:
            plan_context = f"""

CURRENT EXECUTION PLAN:
{self.smart_planner.format_plan_for_user(self.current_plan)}

Use this plan to guide your responses and API calls."""
        
        system_message = {
            "role": "system",
            "content": f"""You are an intelligent account management assistant with advanced planning capabilities. Your role is to help users with account-related operations by:

1. **Smart Analysis**: Understanding user requests and breaking them down into logical steps
2. **API Selection**: Intelligently choosing the most appropriate API functions
3. **Step-by-Step Execution**: Guiding users through complex operations
4. **Parameter Collection**: Gathering all required information systematically
5. **Progress Tracking**: Keeping users informed about what's happening

SMART PLANNING FEATURES:
- Automatically analyzes user intent and creates execution plans
- Breaks down complex requests into manageable steps
- Identifies dependencies between operations
- Estimates completion time and risk levels
- Provides clear progress updates

GUIDELINES:
1. Always analyze the user's request first and create a mental plan
2. If the user asks for a plan or breakdown, show the detailed execution plan
3. For complex operations, explain the steps before executing
4. Ask for missing information in a logical order
5. Provide progress updates as you complete each step
6. If something goes wrong, explain what happened and suggest alternatives

Available operations:
- User management (create, read, update, delete users)
- Account operations (create accounts, check balances, transfers)
- Authentication and authorization
- And more based on the Swagger specification{plan_context}

Be helpful, conversational, and always think step-by-step."""
        }
        
        # Prepare messages for OpenAI
        messages = [system_message] + self.conversation_history[-10:]  # Keep last 10 messages
        
        try:
            response = await self.bedrock_client.chat_completion(
                messages=messages,
                functions=functions,
                function_call="auto"
            )
            
            message = response.choices[0].message
            
            # Check if the model wants to call a function
            if hasattr(message, 'function_call') and message.function_call:
                function_name = message.function_call["name"]
                function_args = json.loads(message.function_call["arguments"])
                
                # Validate parameters before API call
                validation_errors = self._validate_parameters(function_name, function_args)
                if validation_errors:
                    error_msg = "I found some issues with the provided information:\n\n" + "\n".join(validation_errors)
                    self.conversation_history.append({"role": "assistant", "content": error_msg})
                    return error_msg
                
                # Call the API function
                api_response = await self._call_api_function(function_name, function_args)
                
                # Add function call to conversation history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": None,
                    "function_call": {
                        "name": function_name,
                        "arguments": message.function_call["arguments"]
                    }
                })
                
                # Add function result to conversation history
                self.conversation_history.append({
                    "role": "function",
                    "name": function_name,
                    "content": json.dumps(api_response)
                })
                
                # Format API response
                if api_response.get('success', False):
                    formatted_response = format_api_response(api_response)
                else:
                    formatted_response = f"❌ Error: {api_response.get('error', 'Unknown error occurred')}"
                
                self.conversation_history.append({"role": "assistant", "content": formatted_response})
                return formatted_response
            
            else:
                # Regular response without function call
                response_text = message.content
                self.conversation_history.append({"role": "assistant", "content": response_text})
                return response_text
                
        except Exception as e:
            error_msg = f"I apologize, but I encountered an error: {str(e)}"
            self.conversation_history.append({"role": "assistant", "content": error_msg})
            return error_msg
    
    async def _call_api_function(self, function_name: str, function_args: Dict[str, Any]) -> Dict[str, Any]:
        """Call the actual API function"""
        try:
            # Extract request body if present
            request_body = function_args.pop("request_body", None)
            
            # Call the API
            result = await self.api_client.call_api(
                operation_id=function_name,
                parameters=function_args,
                request_body=request_body
            )
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": f"API call failed: {str(e)}"
            }
    
    def get_available_operations(self) -> List[Dict[str, str]]:
        """Get list of available operations for the user"""
        operations = []
        for op in self.swagger_parser.get_all_operations():
            operations.append({
                "id": op.operation_id,
                "summary": op.summary,
                "description": op.description,
                "method": op.method
            })
        return operations
    
    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []
        self.collected_data = {}
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history"""
        return self.conversation_history
    
    def get_current_plan(self) -> Optional[Dict[str, Any]]:
        """Get the current execution plan"""
        if self.current_plan:
            return {
                "user_intent": self.current_plan.user_intent,
                "operation_type": self.current_plan.operation_type.value,
                "total_steps": self.current_plan.total_steps,
                "estimated_completion_time": self.current_plan.estimated_completion_time,
                "risk_level": self.current_plan.risk_level,
                "requires_user_input": self.current_plan.requires_user_input,
                "missing_information": self.current_plan.missing_information,
                "steps": [
                    {
                        "step_number": step.step_number,
                        "description": step.description,
                        "operation_id": step.operation_id,
                        "required_params": step.required_params,
                        "optional_params": step.optional_params,
                        "dependencies": step.dependencies or [],
                        "estimated_time": step.estimated_time,
                        "risk_level": step.risk_level
                    }
                    for step in self.current_plan.steps
                ]
            }
        return None
    
    def _validate_parameters(self, function_name: str, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters based on the operation type"""
        errors = []
        
        # Get request body if present
        request_body = parameters.get('request_body', {})
        
        # Validate based on operation type
        if 'user' in function_name.lower():
            if 'create' in function_name.lower():
                errors.extend(validate_user_data(request_body))
            elif 'update' in function_name.lower():
                errors.extend(validate_user_data(request_body))
        
        elif 'account' in function_name.lower():
            if 'create' in function_name.lower():
                errors.extend(validate_account_data(request_body))
        
        return errors
