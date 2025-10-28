"""
AWS Bedrock Client for LLM operations
"""

import json
import boto3
from typing import Dict, List, Any, Optional
from botocore.exceptions import ClientError, BotoCoreError

class BedrockClient:
    """Client for interacting with AWS Bedrock Claude models"""
    
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, 
                 aws_region: str = "us-east-1", model_id: str = "anthropic.claude-3-sonnet-20240229-v1:0"):
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
        self.aws_region = aws_region
        self.model_id = model_id
        
        # Initialize Bedrock client
        try:
            self.bedrock = boto3.client(
                'bedrock-runtime',
                aws_access_key_id=aws_access_key_id,
                aws_secret_access_key=aws_secret_access_key,
                region_name=aws_region
            )
        except Exception as e:
            raise Exception(f"Failed to initialize Bedrock client: {str(e)}")
    
    def _create_message_payload(self, messages: List[Dict[str, str]], 
                               functions: Optional[List[Dict[str, Any]]] = None,
                               function_call: str = "auto") -> Dict[str, Any]:
        """Create the message payload for Claude"""
        # Convert OpenAI format to Claude format
        claude_messages = []
        
        for message in messages:
            if message["role"] == "system":
                # Claude doesn't have a separate system role, prepend to first user message
                if claude_messages and claude_messages[0]["role"] == "user":
                    claude_messages[0]["content"] = f"System: {message['content']}\n\nUser: {claude_messages[0]['content']}"
                else:
                    # If no user message yet, create one
                    claude_messages.append({
                        "role": "user",
                        "content": f"System: {message['content']}\n\nUser: Please respond to this system message."
                    })
            elif message["role"] == "user":
                claude_messages.append({
                    "role": "user",
                    "content": message["content"]
                })
            elif message["role"] == "assistant":
                claude_messages.append({
                    "role": "assistant", 
                    "content": message["content"]
                })
            elif message["role"] == "function":
                # Convert function call result to assistant message
                claude_messages.append({
                    "role": "assistant",
                    "content": f"Function call result: {message['content']}"
                })
        
        # Create the payload
        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "messages": claude_messages,
            "temperature": 0.7
        }
        
        # Add function calling if provided
        if functions:
            # Convert OpenAI functions to Claude tools format
            tools = []
            for func in functions:
                tool = {
                    "name": func["name"],
                    "description": func["description"],
                    "input_schema": func["parameters"]
                }
                tools.append(tool)
            
            payload["tools"] = tools
            payload["tool_choice"] = "auto" if function_call == "auto" else "any"
        
        return payload
    
    async def chat_completion(self, messages: List[Dict[str, str]], 
                            functions: Optional[List[Dict[str, Any]]] = None,
                            function_call: str = "auto") -> Dict[str, Any]:
        """Create a chat completion using Claude"""
        try:
            payload = self._create_message_payload(messages, functions, function_call)
            
            # Call Bedrock
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps(payload),
                contentType="application/json"
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract content
            content = ""
            function_call_result = None
            
            if 'content' in response_body:
                for block in response_body['content']:
                    if block['type'] == 'text':
                        content += block['text']
                    elif block['type'] == 'tool_use':
                        # Handle function calling
                        function_call_result = {
                            "name": block['name'],
                            "arguments": json.dumps(block['input'])
                        }
            
            # Format response similar to OpenAI format
            result = {
                "choices": [{
                    "message": {
                        "content": content,
                        "role": "assistant"
                    }
                }]
            }
            
            # Add function call if present
            if function_call_result:
                result["choices"][0]["message"]["function_call"] = function_call_result
            
            return result
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"AWS Bedrock error ({error_code}): {error_message}")
        except BotoCoreError as e:
            raise Exception(f"AWS SDK error: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test the Bedrock connection"""
        try:
            # Simple test message
            test_messages = [
                {"role": "user", "content": "Hello, please respond with 'Connection successful'"}
            ]
            
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 10,
                    "messages": test_messages
                }),
                contentType="application/json"
            )
            
            response_body = json.loads(response['body'].read())
            return 'content' in response_body
            
        except Exception as e:
            print(f"Bedrock connection test failed: {str(e)}")
            return False
