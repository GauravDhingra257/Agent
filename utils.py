import re
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

class APIError(Exception):
    """Custom exception for API errors"""
    pass

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> bool:
    """Validate password strength"""
    if len(password) < 8:
        return False
    return True

def validate_user_data(data: Dict[str, Any]) -> List[str]:
    """Validate user creation/update data"""
    errors = []
    
    if 'email' in data and not validate_email(data['email']):
        errors.append("Invalid email format")
    
    if 'password' in data and not validate_password(data['password']):
        errors.append("Password must be at least 8 characters long")
    
    if 'name' in data and (not data['name'] or len(data['name'].strip()) < 2):
        errors.append("Name must be at least 2 characters long")
    
    return errors

def validate_account_data(data: Dict[str, Any]) -> List[str]:
    """Validate account creation data"""
    errors = []
    
    if 'user_id' in data and not data['user_id']:
        errors.append("User ID is required")
    
    if 'account_type' in data:
        valid_types = ['checking', 'savings', 'credit']
        if data['account_type'] not in valid_types:
            errors.append(f"Account type must be one of: {', '.join(valid_types)}")
    
    if 'initial_balance' in data:
        try:
            balance = float(data['initial_balance'])
            if balance < 0:
                errors.append("Initial balance cannot be negative")
        except (ValueError, TypeError):
            errors.append("Initial balance must be a valid number")
    
    return errors

def format_api_response(response: Dict[str, Any]) -> str:
    """Format API response for user display"""
    if not response.get('success', False):
        return f"❌ Error: {response.get('error', 'Unknown error occurred')}"
    
    data = response.get('data', {})
    if not data:
        return "✅ Operation completed successfully"
    
    # Format based on response type
    if isinstance(data, list):
        if len(data) == 0:
            return "📋 No items found"
        
        formatted_items = []
        for item in data[:5]:  # Limit to first 5 items
            formatted_items.append(format_single_item(item))
        
        result = "📋 Found the following items:\n\n" + "\n".join(formatted_items)
        if len(data) > 5:
            result += f"\n\n... and {len(data) - 5} more items"
        
        return result
    
    return format_single_item(data)

def format_single_item(item: Dict[str, Any]) -> str:
    """Format a single item for display"""
    if not isinstance(item, dict):
        return str(item)
    
    formatted_lines = []
    for key, value in item.items():
        if key in ['created_at', 'updated_at'] and value:
            try:
                # Try to format datetime
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                value = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                pass
        
        # Format key name
        key_formatted = key.replace('_', ' ').title()
        
        # Format value
        if isinstance(value, (int, float)):
            if 'balance' in key.lower():
                value = f"${value:,.2f}"
            else:
                value = f"{value:,}"
        elif isinstance(value, str) and len(value) > 50:
            value = value[:47] + "..."
        
        formatted_lines.append(f"• **{key_formatted}**: {value}")
    
    return "\n".join(formatted_lines)

def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks"""
    if not isinstance(text, str):
        return str(text)
    
    # Remove potentially dangerous characters
    text = text.strip()
    text = re.sub(r'[<>"\']', '', text)
    
    return text

def extract_parameters_from_text(text: str, operation_params: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Extract parameters from user text using simple pattern matching"""
    extracted = {}
    text_lower = text.lower()
    
    for param in operation_params:
        param_name = param['name']
        param_type = param.get('type', 'string')
        
        # Look for common patterns
        if param_name in ['email', 'user_email']:
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
            if email_match:
                extracted[param_name] = email_match.group()
        
        elif param_name in ['user_id', 'account_id', 'id']:
            id_match = re.search(r'\b(?:user_|account_)?(\w+)\b', text)
            if id_match:
                extracted[param_name] = id_match.group(1)
        
        elif param_name in ['name', 'full_name', 'user_name']:
            # Look for quoted names or names after "name is"
            name_patterns = [
                r'name is ["\']?([^"\']+)["\']?',
                r'["\']([^"\']+)["\']',
                r'call(?:ed|ing) (?:me )?["\']?([^"\']+)["\']?'
            ]
            for pattern in name_patterns:
                name_match = re.search(pattern, text_lower)
                if name_match:
                    extracted[param_name] = name_match.group(1).strip()
                    break
        
        elif param_name in ['account_type', 'type']:
            type_match = re.search(r'\b(checking|savings|credit)\b', text_lower)
            if type_match:
                extracted[param_name] = type_match.group(1)
        
        elif param_name in ['balance', 'amount', 'initial_balance']:
            amount_match = re.search(r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', text)
            if amount_match:
                amount_str = amount_match.group(1).replace(',', '')
                try:
                    extracted[param_name] = float(amount_str)
                except ValueError:
                    pass
    
    return extracted

def create_parameter_prompt(operation_name: str, missing_params: List[Dict[str, Any]]) -> str:
    """Create a user-friendly prompt for missing parameters"""
    if not missing_params:
        return ""
    
    param_descriptions = []
    for param in missing_params:
        name = param['name'].replace('_', ' ').title()
        desc = param.get('description', '')
        param_type = param.get('type', 'text')
        
        if param_type == 'email':
            param_descriptions.append(f"• **{name}** (email address): {desc}")
        elif param_type == 'integer':
            param_descriptions.append(f"• **{name}** (number): {desc}")
        elif 'password' in name.lower():
            param_descriptions.append(f"• **{name}** (password, min 8 characters): {desc}")
        else:
            param_descriptions.append(f"• **{name}**: {desc}")
    
    return f"""I need some additional information to {operation_name.replace('_', ' ')}:

{chr(10).join(param_descriptions)}

Please provide the missing information."""
