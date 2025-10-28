# Account Management Chatbot

An intelligent LLM-powered chatbot that can interact with account management APIs using Swagger specifications. The chatbot can understand user requests, identify the appropriate API endpoints, collect required parameters, and make API calls automatically.

## Features

- 🤖 **Intelligent API Selection**: Automatically identifies the right API endpoint based on user requests
- 📋 **Smart Parameter Collection**: Asks for missing required parameters before making API calls
- 🔄 **Conversational Flow**: Maintains context throughout the conversation
- 🌐 **Web Interface**: Beautiful, responsive chat interface
- 📡 **Swagger Integration**: Works with any OpenAPI 3.0 specification
- 🔧 **Function Calling**: Uses AWS Bedrock's function calling capabilities for precise API interactions

## Quick Start

### Prerequisites

- Python 3.8+
- AWS Account with Bedrock access
- AWS Access Key ID and Secret Access Key
- Account management service with Swagger/OpenAPI specification

### Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```env
   AWS_ACCESS_KEY_ID=your_aws_access_key_here
   AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
   AWS_REGION=us-east-1
   BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
   ACCOUNT_SERVICE_BASE_URL=http://localhost:8000
   PORT=8001
   ```

4. **Test Bedrock connection**:
   ```bash
   python test_bedrock.py
   ```

5. **Start the chatbot**:
   ```bash
   python start.py
   ```

6. **Open your browser** and go to `http://localhost:8001`

## Configuration

### Environment Variables

- `AWS_ACCESS_KEY_ID`: Your AWS Access Key ID (required)
- `AWS_SECRET_ACCESS_KEY`: Your AWS Secret Access Key (required)
- `AWS_REGION`: AWS region for Bedrock (default: us-east-1)
- `BEDROCK_MODEL_ID`: Bedrock model ID (default: anthropic.claude-3-sonnet-20240229-v1:0)
- `ACCOUNT_SERVICE_BASE_URL`: Base URL of your account management service (default: http://localhost:8000)
- `PORT`: Port for the chatbot server (default: 8001)

### Swagger Specification

The chatbot automatically loads the Swagger specification from `{ACCOUNT_SERVICE_BASE_URL}/swagger.json`. Make sure your account management service exposes its API specification at this endpoint.

Alternatively, you can modify the `swagger_url` in `main.py` to point to a local file or different URL.

## Usage Examples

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

## API Endpoints

The chatbot provides several REST endpoints:

- `GET /` - Chat interface
- `POST /chat` - Send messages to the chatbot
- `GET /operations` - List available API operations
- `POST /reset` - Reset conversation history
- `GET /health` - Health check

## Architecture

### Components

1. **SwaggerParser** (`swagger_parser.py`): Parses OpenAPI specifications and extracts operation details
2. **APIClient** (`api_client.py`): Handles HTTP requests to the account management service
3. **LLMAgent** (`llm_agent.py`): Core chatbot logic with OpenAI integration
4. **FastAPI Server** (`main.py`): Web server and API endpoints
5. **Web Interface** (`templates/chat.html`): Frontend chat interface

### How It Works

1. **Initialization**: The chatbot loads the Swagger specification and creates function definitions
2. **User Input**: User sends a message through the web interface
3. **Intent Recognition**: The LLM analyzes the user's request and identifies the appropriate API operation
4. **Parameter Collection**: If required parameters are missing, the bot asks for them
5. **API Call**: Once all parameters are collected, the bot makes the API call
6. **Response**: The bot formats and presents the API response to the user

## Customization

### Adding New API Operations

The chatbot automatically discovers all operations from the Swagger specification. To add new operations:

1. Update your account management service's Swagger specification
2. Restart the chatbot to reload the specification

### Customizing Responses

Modify the system message in `llm_agent.py` to change the bot's behavior and personality.

### Styling the Interface

Edit `templates/chat.html` to customize the appearance of the chat interface.

## Error Handling

The chatbot handles various error scenarios:

- **API Connection Errors**: Shows appropriate error messages when the account service is unavailable
- **Missing Parameters**: Asks for required information before making API calls
- **Invalid Responses**: Handles API errors gracefully and explains them to the user
- **Network Issues**: Provides fallback responses when network requests fail

## Development

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### Testing

You can test the chatbot using the web interface or by making direct API calls:

```bash
# Test chat endpoint
curl -X POST "http://localhost:8001/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a new user account"}'

# Check health
curl "http://localhost:8001/health"

# Get available operations
curl "http://localhost:8001/operations"
```

## Troubleshooting

### Common Issues

1. **"Chatbot not initialized" error**:
   - Check that your AWS credentials are set correctly
   - Ensure the account service is running and accessible
   - Verify the Swagger specification is available

2. **API calls failing**:
   - Check the account service URL and port
   - Verify the Swagger specification matches your API
   - Check network connectivity

3. **AWS Bedrock errors**:
   - Verify your AWS credentials are valid
   - Check that Bedrock access is enabled in your AWS account
   - Ensure you have the correct IAM permissions
   - Verify the model ID is correct for your region

4. **"Access Denied" errors**:
   - Check IAM permissions for Bedrock
   - Verify model access is approved in AWS Console
   - Ensure you're using the correct AWS region

### Logs

The application logs important events to the console. Check the terminal output for detailed error messages.

## License

This project is open source and available under the MIT License.

## Additional Resources

- **[BEDROCK_SETUP.md](BEDROCK_SETUP.md)** - Detailed AWS Bedrock setup guide
- **[SMART_FEATURES.md](SMART_FEATURES.md)** - Smart planning and API selection features
- **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - Technical architecture overview

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.
