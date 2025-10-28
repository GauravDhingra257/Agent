# Account Management Chatbot - Project Overview

## 🎯 Project Summary

This project implements an intelligent LLM-powered chatbot that can interact with account management APIs using Swagger/OpenAPI specifications. The chatbot uses OpenAI's function calling capabilities to automatically identify the right API endpoints, collect required parameters, and make API calls based on user requests.

## 🏗️ Architecture

### Core Components

1. **SwaggerParser** (`swagger_parser.py`)
   - Parses OpenAPI 3.0 specifications
   - Extracts operation details, parameters, and schemas
   - Provides query methods for operations

2. **APIClient** (`api_client.py`)
   - Handles HTTP requests to the account management service
   - Supports all HTTP methods (GET, POST, PUT, DELETE, PATCH)
   - Manages path parameters, query parameters, and request bodies

3. **LLMAgent** (`llm_agent.py`)
   - Core chatbot logic with OpenAI integration
   - Converts Swagger operations to OpenAI function definitions
   - Handles conversation flow and parameter collection
   - Validates parameters before API calls

4. **FastAPI Server** (`main.py`)
   - Web server with REST API endpoints
   - Serves the chat interface
   - Manages chatbot lifecycle

5. **Web Interface** (`templates/chat.html`)
   - Modern, responsive chat UI
   - Real-time messaging
   - Error handling and status indicators

6. **Utilities** (`utils.py`)
   - Input validation and sanitization
   - Response formatting
   - Parameter extraction from text

## 🚀 Key Features

### Intelligent API Selection
- Automatically identifies the most appropriate API endpoint based on user intent
- Uses OpenAI's function calling to map user requests to API operations

### Smart Parameter Collection
- Asks for missing required parameters before making API calls
- Validates input data (email format, password strength, etc.)
- Extracts parameters from natural language using pattern matching

### Conversational Flow
- Maintains conversation context across multiple interactions
- Handles follow-up questions and clarifications
- Provides helpful error messages and guidance

### Robust Error Handling
- Validates parameters before API calls
- Handles API errors gracefully
- Provides user-friendly error messages
- Sanitizes input to prevent injection attacks

## 📁 File Structure

```
├── main.py                 # FastAPI server and endpoints
├── llm_agent.py           # Core chatbot logic
├── swagger_parser.py      # Swagger/OpenAPI parser
├── api_client.py          # HTTP client for API calls
├── utils.py               # Utility functions and validation
├── config.py              # Configuration management
├── start.py               # Startup script with checks
├── setup.py               # Setup and installation script
├── demo.py                # Demo and testing script
├── mock_api_server.py     # Mock API server for testing
├── requirements.txt       # Python dependencies
├── sample_swagger.json    # Sample Swagger specification
├── templates/
│   └── chat.html          # Web chat interface
├── README.md              # User documentation
└── PROJECT_OVERVIEW.md    # This file
```

## 🔧 Setup and Usage

### Quick Start
```bash
# 1. Setup
python setup.py

# 2. Configure
# Edit .env file with your OpenAI API key

# 3. Start mock server (optional)
python mock_api_server.py

# 4. Start chatbot
python start.py

# 5. Open browser
# Go to http://localhost:8001
```

### Configuration
- **OpenAI API Key**: Required for LLM functionality
- **Account Service URL**: Base URL of your account management service
- **Port**: Port for the chatbot server (default: 8001)

## 🎭 Usage Examples

### Creating a User
```
User: "I want to create a new user account"
Bot: "I'll help you create a new user account. I need some information:
- Email address
- Full name  
- Password (minimum 8 characters)

What email address would you like to use?"
```

### Checking Account Balance
```
User: "What's the balance of account 12345?"
Bot: "I'll check the balance for account 12345..."
[API call made]
Bot: "The current balance for account 12345 is $1,250.50 USD"
```

### Getting User Information
```
User: "Show me details for user john@example.com"
Bot: "I'll retrieve the user details for john@example.com..."
[API call made]
Bot: "Here are the details for john@example.com:
- Name: John Doe
- Email: john@example.com
- User ID: user_123
- Created: 2024-01-15T10:30:00Z"
```

## 🔌 API Integration

### Swagger Specification
The chatbot automatically loads the Swagger specification from:
- `{ACCOUNT_SERVICE_BASE_URL}/swagger.json` (default)
- Or a local file path (configurable)

### Supported Operations
- User management (create, read, update, delete)
- Account operations (create accounts, check balances)
- Any operation defined in the Swagger specification

### Function Calling
- Converts Swagger operations to OpenAI function definitions
- Automatically maps user requests to appropriate functions
- Handles parameter validation and type conversion

## 🛡️ Security Features

### Input Validation
- Email format validation
- Password strength requirements
- Parameter type checking
- Required field validation

### Input Sanitization
- Removes potentially dangerous characters
- Prevents injection attacks
- Validates data types and formats

### Error Handling
- Graceful API error handling
- User-friendly error messages
- Input validation with helpful feedback

## 🧪 Testing

### Mock API Server
- `mock_api_server.py` provides a complete mock API
- Includes sample data for testing
- Supports all operations defined in the Swagger spec

### Demo Script
- `demo.py` shows example conversations
- Demonstrates key features
- Can be run without the web interface

### Health Checks
- API connectivity monitoring
- Service status indicators
- Automatic error detection

## 🔄 Extensibility

### Adding New Operations
1. Update your account service's Swagger specification
2. Restart the chatbot to reload the specification
3. New operations are automatically available

### Customizing Responses
- Modify system messages in `llm_agent.py`
- Update response formatting in `utils.py`
- Customize the web interface in `templates/chat.html`

### Adding Validation Rules
- Extend validation functions in `utils.py`
- Add new parameter validation logic
- Customize error messages

## 📊 Performance

### Optimization Features
- Conversation history limiting (last 10 messages)
- Async/await for non-blocking operations
- Efficient parameter extraction
- Cached function definitions

### Scalability
- Stateless design (except conversation history)
- Can handle multiple concurrent users
- Efficient memory usage
- Fast API response times

## 🐛 Troubleshooting

### Common Issues
1. **"Chatbot not initialized"**: Check OpenAI API key and service connectivity
2. **API calls failing**: Verify account service URL and Swagger specification
3. **OpenAI errors**: Check API key validity and rate limits

### Debug Mode
- Enable detailed logging in `main.py`
- Check console output for error messages
- Use health check endpoint: `GET /health`

## 🚀 Future Enhancements

### Potential Improvements
- Multi-language support
- Advanced parameter extraction using NLP
- Conversation persistence
- User authentication and sessions
- API rate limiting and caching
- Advanced error recovery
- Custom function definitions
- Integration with multiple APIs

### Advanced Features
- Voice input/output
- File upload support
- Batch operations
- Advanced analytics
- Custom workflows
- Integration with external services

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Areas for contribution:
- Additional validation rules
- New API integrations
- UI/UX improvements
- Performance optimizations
- Documentation updates
- Bug fixes and feature requests
