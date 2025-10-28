"""
Smart Planning Module for API Selection and Step Breakdown
This module provides intelligent analysis of user requests and breaks them down into actionable steps.
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class OperationType(Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    SEARCH = "search"
    AUTHENTICATE = "authenticate"
    TRANSFER = "transfer"
    BALANCE = "balance"

@dataclass
class Step:
    """Represents a single step in a multi-step operation"""
    step_number: int
    description: str
    operation_id: str
    required_params: List[str]
    optional_params: List[str]
    dependencies: List[int] = None  # Steps that must be completed first
    estimated_time: str = "immediate"
    risk_level: str = "low"

@dataclass
class Plan:
    """Represents a complete plan for handling a user request"""
    user_intent: str
    operation_type: OperationType
    steps: List[Step]
    total_steps: int
    estimated_completion_time: str
    risk_level: str
    requires_user_input: bool
    missing_information: List[str]

class SmartPlanner:
    """Intelligent planner that analyzes user requests and creates execution plans"""
    
    def __init__(self, swagger_parser):
        self.swagger_parser = swagger_parser
        self.operations = swagger_parser.get_all_operations()
        
        # Intent patterns for different operation types
        self.intent_patterns = {
            OperationType.CREATE: [
                r"create", "add", "new", "register", "sign up", "open", "start"
            ],
            OperationType.READ: [
                r"show", "get", "find", "search", "list", "display", "view", "check", "see"
            ],
            OperationType.UPDATE: [
                r"update", "modify", "change", "edit", "revise", "correct"
            ],
            OperationType.DELETE: [
                r"delete", "remove", "close", "cancel", "terminate"
            ],
            OperationType.BALANCE: [
                r"balance", "amount", "money", "funds", "cash", "dollars"
            ],
            OperationType.TRANSFER: [
                r"transfer", "move", "send", "pay", "deposit", "withdraw"
            ]
        }
        
        # Entity extraction patterns
        self.entity_patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "user_id": r'\buser[_-]?(\w+)\b',
            "account_id": r'\bacc[ount]?[_-]?(\w+)\b',
            "amount": r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            "account_type": r'\b(checking|savings|credit|debit)\b',
            "name": r'["\']([^"\']+)["\']|name is ([^,]+)',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        }
    
    def analyze_request(self, user_input: str) -> Plan:
        """Analyze user request and create an execution plan"""
        user_input_lower = user_input.lower()
        
        # Step 1: Determine operation type
        operation_type = self._detect_operation_type(user_input_lower)
        
        # Step 2: Extract entities and parameters
        extracted_entities = self._extract_entities(user_input)
        
        # Step 3: Find matching operations
        matching_operations = self._find_matching_operations(operation_type, user_input_lower)
        
        # Step 4: Create execution plan
        plan = self._create_execution_plan(
            user_input, operation_type, extracted_entities, matching_operations
        )
        
        return plan
    
    def _detect_operation_type(self, user_input: str) -> OperationType:
        """Detect the type of operation the user wants to perform"""
        for op_type, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, user_input):
                    return op_type
        
        # Default to read if no clear intent
        return OperationType.READ
    
    def _extract_entities(self, user_input: str) -> Dict[str, Any]:
        """Extract entities and parameters from user input"""
        entities = {}
        
        for entity_type, pattern in self.entity_patterns.items():
            matches = re.findall(pattern, user_input, re.IGNORECASE)
            if matches:
                if entity_type in ["user_id", "account_id"]:
                    entities[entity_type] = matches[0] if isinstance(matches[0], str) else matches[0][0]
                elif entity_type == "amount":
                    # Convert amount to float
                    amount_str = matches[0].replace(',', '')
                    try:
                        entities[entity_type] = float(amount_str)
                    except ValueError:
                        entities[entity_type] = matches[0]
                else:
                    entities[entity_type] = matches[0] if isinstance(matches[0], str) else matches[0][0]
        
        return entities
    
    def _find_matching_operations(self, operation_type: OperationType, user_input: str) -> List[Dict]:
        """Find operations that match the user's intent"""
        matching_ops = []
        
        for op in self.operations:
            score = self._calculate_operation_score(op, operation_type, user_input)
            if score > 0:
                matching_ops.append({
                    "operation": op,
                    "score": score,
                    "confidence": min(score / 10, 1.0)
                })
        
        # Sort by score (highest first)
        matching_ops.sort(key=lambda x: x["score"], reverse=True)
        return matching_ops
    
    def _calculate_operation_score(self, operation: Any, operation_type: OperationType, user_input: str) -> int:
        """Calculate how well an operation matches the user's intent"""
        score = 0
        
        # Check operation name and description
        op_text = f"{operation.operation_id} {operation.summary} {operation.description}".lower()
        
        # Type matching
        if operation_type.value in op_text:
            score += 5
        
        # Keyword matching
        keywords = user_input.split()
        for keyword in keywords:
            if keyword in op_text:
                score += 1
        
        # Method matching
        if operation_type == OperationType.CREATE and operation.method == "POST":
            score += 3
        elif operation_type == OperationType.READ and operation.method == "GET":
            score += 3
        elif operation_type == OperationType.UPDATE and operation.method == "PUT":
            score += 3
        elif operation_type == OperationType.DELETE and operation.method == "DELETE":
            score += 3
        
        return score
    
    def _create_execution_plan(self, user_input: str, operation_type: OperationType, 
                             entities: Dict[str, Any], matching_operations: List[Dict]) -> Plan:
        """Create a detailed execution plan"""
        if not matching_operations:
            return Plan(
                user_intent=user_input,
                operation_type=operation_type,
                steps=[],
                total_steps=0,
                estimated_completion_time="unknown",
                risk_level="high",
                requires_user_input=True,
                missing_information=["No matching operations found"]
            )
        
        # Select the best matching operation
        best_match = matching_operations[0]
        operation = best_match["operation"]
        
        # Create steps
        steps = self._create_steps(operation, entities, operation_type)
        
        # Calculate plan metrics
        total_steps = len(steps)
        estimated_time = self._estimate_completion_time(steps)
        risk_level = self._assess_risk_level(steps, entities)
        missing_info = self._identify_missing_information(steps, entities)
        
        return Plan(
            user_intent=user_input,
            operation_type=operation_type,
            steps=steps,
            total_steps=total_steps,
            estimated_completion_time=estimated_time,
            risk_level=risk_level,
            requires_user_input=len(missing_info) > 0,
            missing_information=missing_info
        )
    
    def _create_steps(self, operation: Any, entities: Dict[str, Any], operation_type: OperationType) -> List[Step]:
        """Create detailed steps for executing an operation"""
        steps = []
        
        # Step 1: Validate and collect parameters
        required_params = [p for p in operation.parameters if p.required]
        optional_params = [p for p in operation.parameters if not p.required]
        
        missing_required = []
        for param in required_params:
            if param.name not in entities:
                missing_required.append(param.name)
        
        if missing_required:
            steps.append(Step(
                step_number=1,
                description=f"Collect missing required parameters: {', '.join(missing_required)}",
                operation_id="collect_parameters",
                required_params=missing_required,
                optional_params=[],
                estimated_time="user_dependent",
                risk_level="low"
            ))
        
        # Step 2: Validate data
        validation_params = []
        if operation_type == OperationType.CREATE:
            if "user" in operation.operation_id.lower():
                validation_params = ["email", "password", "name"]
            elif "account" in operation.operation_id.lower():
                validation_params = ["user_id", "account_type"]
        
        if validation_params:
            steps.append(Step(
                step_number=2,
                description="Validate input data (email format, password strength, etc.)",
                operation_id="validate_data",
                required_params=validation_params,
                optional_params=[],
                dependencies=[1] if missing_required else [],
                estimated_time="immediate",
                risk_level="medium"
            ))
        
        # Step 3: Execute API call
        api_step_num = len(steps) + 1
        steps.append(Step(
            step_number=api_step_num,
            description=f"Execute {operation.method} {operation.path}",
            operation_id=operation.operation_id,
            required_params=[p.name for p in required_params],
            optional_params=[p.name for p in optional_params],
            dependencies=list(range(1, api_step_num)),
            estimated_time="1-3 seconds",
            risk_level="medium"
        ))
        
        # Step 4: Process response
        steps.append(Step(
            step_number=api_step_num + 1,
            description="Process and format API response",
            operation_id="format_response",
            required_params=[],
            optional_params=[],
            dependencies=[api_step_num],
            estimated_time="immediate",
            risk_level="low"
        ))
        
        return steps
    
    def _estimate_completion_time(self, steps: List[Step]) -> str:
        """Estimate total completion time"""
        if not steps:
            return "unknown"
        
        total_time = 0
        for step in steps:
            if step.estimated_time == "immediate":
                total_time += 1
            elif step.estimated_time == "1-3 seconds":
                total_time += 2
            elif step.estimated_time == "user_dependent":
                return "depends on user input"
        
        if total_time <= 5:
            return f"{total_time} seconds"
        else:
            return f"{total_time//60} minutes"
    
    def _assess_risk_level(self, steps: List[Step], entities: Dict[str, Any]) -> str:
        """Assess the risk level of the operation"""
        risk_factors = 0
        
        # Check for sensitive operations
        for step in steps:
            if "delete" in step.operation_id.lower():
                risk_factors += 3
            elif "create" in step.operation_id.lower():
                risk_factors += 1
            elif "update" in step.operation_id.lower():
                risk_factors += 2
        
        # Check for missing critical information
        if not entities.get("email") and "user" in str(steps):
            risk_factors += 1
        if not entities.get("user_id") and "account" in str(steps):
            risk_factors += 1
        
        if risk_factors >= 3:
            return "high"
        elif risk_factors >= 1:
            return "medium"
        else:
            return "low"
    
    def _identify_missing_information(self, steps: List[Step], entities: Dict[str, Any]) -> List[str]:
        """Identify what information is missing"""
        missing = []
        
        for step in steps:
            for param in step.required_params:
                if param not in entities:
                    missing.append(param)
        
        return list(set(missing))
    
    def format_plan_for_user(self, plan: Plan) -> str:
        """Format the execution plan for user display"""
        if not plan.steps:
            return f"❌ I couldn't find any suitable operations for: '{plan.user_intent}'\n\nPlease try rephrasing your request or ask for help with available operations."
        
        formatted = f"🎯 **Execution Plan for: {plan.user_intent}**\n\n"
        formatted += f"📊 **Plan Summary:**\n"
        formatted += f"• Operation Type: {plan.operation_type.value.title()}\n"
        formatted += f"• Total Steps: {plan.total_steps}\n"
        formatted += f"• Estimated Time: {plan.estimated_completion_time}\n"
        formatted += f"• Risk Level: {plan.risk_level.title()}\n\n"
        
        if plan.requires_user_input:
            formatted += f"⚠️ **Missing Information:**\n"
            for info in plan.missing_information:
                formatted += f"• {info.replace('_', ' ').title()}\n"
            formatted += "\n"
        
        formatted += f"📋 **Execution Steps:**\n"
        for step in plan.steps:
            status = "⏳" if step.estimated_time == "user_dependent" else "✅"
            formatted += f"{status} **Step {step.step_number}:** {step.description}\n"
            if step.dependencies:
                deps = ", ".join([f"Step {d}" for d in step.dependencies])
                formatted += f"   └─ Depends on: {deps}\n"
            formatted += f"   └─ Time: {step.estimated_time} | Risk: {step.risk_level}\n\n"
        
        return formatted
