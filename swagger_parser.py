import json
import httpx
from typing import Dict, List, Any, Optional
from pydantic import BaseModel

class Parameter(BaseModel):
    name: str
    in_: str  # "query", "path", "body", "header"
    required: bool = False
    type_: str = "string"
    description: str = ""
    schema_: Optional[Dict[str, Any]] = None

class Operation(BaseModel):
    operation_id: str
    summary: str
    description: str
    method: str
    path: str
    parameters: List[Parameter] = []
    request_body: Optional[Dict[str, Any]] = None
    responses: Dict[str, Any] = {}

class SwaggerParser:
    def __init__(self, swagger_url: str):
        self.swagger_url = swagger_url
        self.spec = None
        self.operations = []
    
    async def load_swagger_spec(self) -> Dict[str, Any]:
        """Load Swagger specification from URL or file"""
        try:
            if self.swagger_url.startswith(('http://', 'https://')):
                async with httpx.AsyncClient() as client:
                    response = await client.get(self.swagger_url)
                    response.raise_for_status()
                    self.spec = response.json()
            else:
                with open(self.swagger_url, 'r') as f:
                    self.spec = json.load(f)
            
            await self._parse_operations()
            return self.spec
        except Exception as e:
            raise Exception(f"Failed to load Swagger spec: {str(e)}")
    
    async def _parse_operations(self):
        """Parse operations from Swagger spec"""
        if not self.spec:
            return
        
        paths = self.spec.get('paths', {})
        for path, path_item in paths.items():
            for method, operation in path_item.items():
                if method.lower() in ['get', 'post', 'put', 'delete', 'patch']:
                    op = Operation(
                        operation_id=operation.get('operationId', f"{method}_{path.replace('/', '_').strip('_')}"),
                        summary=operation.get('summary', ''),
                        description=operation.get('description', ''),
                        method=method.upper(),
                        path=path,
                        parameters=self._parse_parameters(operation.get('parameters', [])),
                        request_body=operation.get('requestBody'),
                        responses=operation.get('responses', {})
                    )
                    self.operations.append(op)
    
    def _parse_parameters(self, params: List[Dict]) -> List[Parameter]:
        """Parse parameters from Swagger operation"""
        parsed_params = []
        for param in params:
            p = Parameter(
                name=param.get('name', ''),
                in_=param.get('in', 'query'),
                required=param.get('required', False),
                type_=param.get('schema', {}).get('type', 'string'),
                description=param.get('description', ''),
                schema_=param.get('schema')
            )
            parsed_params.append(p)
        return parsed_params
    
    def get_operations_by_tag(self, tag: str) -> List[Operation]:
        """Get operations filtered by tag"""
        return [op for op in self.operations if tag.lower() in op.summary.lower() or tag.lower() in op.description.lower()]
    
    def get_operation_by_id(self, operation_id: str) -> Optional[Operation]:
        """Get operation by operation ID"""
        for op in self.operations:
            if op.operation_id == operation_id:
                return op
        return None
    
    def get_all_operations(self) -> List[Operation]:
        """Get all available operations"""
        return self.operations
    
    def get_required_parameters(self, operation_id: str) -> List[Parameter]:
        """Get required parameters for an operation"""
        op = self.get_operation_by_id(operation_id)
        if op:
            return [p for p in op.parameters if p.required]
        return []
    
    def get_operation_schema(self, operation_id: str) -> Dict[str, Any]:
        """Get complete schema for an operation"""
        op = self.get_operation_by_id(operation_id)
        if not op:
            return {}
        
        return {
            "operation_id": op.operation_id,
            "summary": op.summary,
            "description": op.description,
            "method": op.method,
            "path": op.path,
            "parameters": [p.dict() for p in op.parameters],
            "request_body": op.request_body,
            "responses": op.responses
        }
