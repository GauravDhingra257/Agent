import httpx
import json
from typing import Dict, Any, Optional
from swagger_parser import SwaggerParser, Operation

class APIClient:
    def __init__(self, base_url: str, swagger_parser: SwaggerParser):
        self.base_url = base_url.rstrip('/')
        self.swagger_parser = swagger_parser
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def call_api(self, operation_id: str, parameters: Dict[str, Any] = None, 
                      request_body: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call API operation with given parameters"""
        operation = self.swagger_parser.get_operation_by_id(operation_id)
        if not operation:
            raise ValueError(f"Operation {operation_id} not found")
        
        # Build URL with path parameters
        url = self.base_url + operation.path
        if parameters:
            for param in operation.parameters:
                if param.in_ == "path" and param.name in parameters:
                    url = url.replace(f"{{{param.name}}}", str(parameters[param.name]))
        
        # Prepare request parameters
        request_params = {}
        headers = {"Content-Type": "application/json"}
        
        if parameters:
            for param in operation.parameters:
                if param.in_ == "query" and param.name in parameters:
                    request_params[param.name] = parameters[param.name]
                elif param.in_ == "header" and param.name in parameters:
                    headers[param.name] = str(parameters[param.name])
        
        try:
            if operation.method == "GET":
                response = await self.client.get(url, params=request_params, headers=headers)
            elif operation.method == "POST":
                response = await self.client.post(
                    url, 
                    params=request_params, 
                    headers=headers,
                    json=request_body
                )
            elif operation.method == "PUT":
                response = await self.client.put(
                    url, 
                    params=request_params, 
                    headers=headers,
                    json=request_body
                )
            elif operation.method == "DELETE":
                response = await self.client.delete(url, params=request_params, headers=headers)
            elif operation.method == "PATCH":
                response = await self.client.patch(
                    url, 
                    params=request_params, 
                    headers=headers,
                    json=request_body
                )
            else:
                raise ValueError(f"Unsupported HTTP method: {operation.method}")
            
            response.raise_for_status()
            return {
                "status_code": response.status_code,
                "data": response.json() if response.content else {},
                "success": True
            }
        
        except httpx.HTTPStatusError as e:
            return {
                "status_code": e.response.status_code,
                "error": f"HTTP {e.response.status_code}: {e.response.text}",
                "success": False
            }
        except Exception as e:
            return {
                "status_code": 500,
                "error": f"Request failed: {str(e)}",
                "success": False
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
