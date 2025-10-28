# AWS Bedrock Setup Guide

## 🚀 Setting up AWS Bedrock for the Account Management Chatbot

This guide will help you configure AWS Bedrock to work with the Account Management Chatbot.

## Prerequisites

1. **AWS Account**: You need an active AWS account
2. **Bedrock Access**: Ensure you have access to Amazon Bedrock in your AWS region
3. **IAM Permissions**: Your AWS credentials need appropriate permissions

## Step 1: Enable Bedrock in Your AWS Account

### 1.1 Access Bedrock Console
1. Log in to your AWS Console
2. Navigate to Amazon Bedrock service
3. Go to "Model access" in the left sidebar

### 1.2 Request Model Access
1. Click "Request model access"
2. Select "Anthropic" as the provider
3. Choose "Claude 3 Sonnet" model
4. Submit the request (may take a few minutes to approve)

### 1.3 Verify Access
1. Go to "Playground" in Bedrock console
2. Select "Claude 3 Sonnet" model
3. Test with a simple prompt to verify access

## Step 2: Create IAM User and Credentials

### 2.1 Create IAM User
1. Go to IAM console
2. Click "Users" → "Create user"
3. Enter username: `bedrock-chatbot-user`
4. Select "Programmatic access"

### 2.2 Attach Policies
Attach the following policies to your user:
- `AmazonBedrockFullAccess` (for full access)
- Or create a custom policy with minimal permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream"
            ],
            "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
        }
    ]
}
```

### 2.3 Create Access Keys
1. Go to "Security credentials" tab
2. Click "Create access key"
3. Choose "Application running outside AWS"
4. Download the credentials (CSV file)

## Step 3: Configure Environment Variables

### 3.1 Create .env File
Create a `.env` file in your project root:

```env
# AWS Credentials
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here

# AWS Configuration
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# Service Configuration
ACCOUNT_SERVICE_BASE_URL=http://localhost:8000
PORT=8001
```

### 3.2 Available Regions
Bedrock is available in these regions:
- `us-east-1` (N. Virginia) - **Recommended**
- `us-west-2` (Oregon)
- `ap-southeast-1` (Singapore)
- `ap-northeast-1` (Tokyo)
- `eu-west-1` (Ireland)
- `ca-central-1` (Canada)

### 3.3 Available Models
You can use different Claude models:
- `anthropic.claude-3-sonnet-20240229-v1:0` (Recommended)
- `anthropic.claude-3-haiku-20240307-v1:0` (Faster, cheaper)
- `anthropic.claude-3-opus-20240229-v1:0` (Most capable)

## Step 4: Test the Setup

### 4.1 Run Setup Script
```bash
python setup.py
```

### 4.2 Test Bedrock Connection
```bash
python start.py
```

The script will:
1. Check your AWS credentials
2. Test Bedrock connection
3. Start the chatbot server

### 4.3 Verify in Browser
1. Open `http://localhost:8001`
2. Send a test message
3. Check that you get a response from Claude

## Troubleshooting

### Common Issues

#### 1. "Access Denied" Error
**Problem**: AWS credentials don't have Bedrock permissions
**Solution**: 
- Check IAM user has `AmazonBedrockFullAccess` policy
- Verify the user is in the correct AWS region
- Ensure Bedrock model access is approved

#### 2. "Model Not Found" Error
**Problem**: Model ID is incorrect or not available in your region
**Solution**:
- Check the model ID in your `.env` file
- Verify the model is available in your AWS region
- Try a different model ID

#### 3. "Invalid Credentials" Error
**Problem**: AWS credentials are incorrect
**Solution**:
- Double-check `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- Ensure there are no extra spaces or characters
- Try creating new access keys

#### 4. "Region Not Supported" Error
**Problem**: Bedrock is not available in your selected region
**Solution**:
- Change `AWS_REGION` to a supported region (e.g., `us-east-1`)
- Update your IAM user to work in the new region

### Debug Mode

Enable debug logging by setting:
```env
BEDROCK_DEBUG=true
```

This will show detailed logs of Bedrock API calls.

## Cost Considerations

### Pricing (as of 2024)
- **Claude 3 Sonnet**: ~$3.00 per 1M input tokens, ~$15.00 per 1M output tokens
- **Claude 3 Haiku**: ~$0.25 per 1M input tokens, ~$1.25 per 1M output tokens
- **Claude 3 Opus**: ~$15.00 per 1M input tokens, ~$75.00 per 1M output tokens

### Cost Optimization Tips
1. **Use Haiku for simple tasks**: Faster and cheaper for basic operations
2. **Implement caching**: Cache responses to reduce API calls
3. **Set usage limits**: Configure AWS budgets and alerts
4. **Monitor usage**: Use CloudWatch to track API calls and costs

## Security Best Practices

### 1. Credential Management
- Never commit `.env` file to version control
- Use AWS IAM roles when possible (for EC2/ECS deployment)
- Rotate access keys regularly

### 2. Network Security
- Use VPC endpoints for Bedrock (if available)
- Implement proper firewall rules
- Use HTTPS for all communications

### 3. Data Privacy
- Be aware that data sent to Bedrock may be logged by AWS
- Consider data residency requirements
- Implement data encryption if needed

## Advanced Configuration

### Custom Model Configuration
You can customize the model behavior by modifying the Bedrock client:

```python
# In bedrock_client.py
payload = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 4000,  # Adjust response length
    "temperature": 0.7,  # Adjust creativity (0.0-1.0)
    "top_p": 0.9,        # Adjust response diversity
    "messages": claude_messages
}
```

### Multiple Model Support
To use different models for different tasks:

```python
# Create multiple Bedrock clients
sonnet_client = BedrockClient(..., model_id="anthropic.claude-3-sonnet-20240229-v1:0")
haiku_client = BedrockClient(..., model_id="anthropic.claude-3-haiku-20240307-v1:0")

# Use appropriate model based on task complexity
if simple_task:
    response = await haiku_client.chat_completion(messages)
else:
    response = await sonnet_client.chat_completion(messages)
```

## Support and Resources

### AWS Documentation
- [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)
- [Claude Models in Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-claude.html)
- [IAM Permissions for Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/security-iam.html)

### Community Support
- AWS Bedrock Forum
- Anthropic Community
- GitHub Issues (for this project)

### Getting Help
If you encounter issues:
1. Check the troubleshooting section above
2. Review AWS CloudWatch logs
3. Test with AWS Bedrock Playground
4. Contact AWS Support (if you have a support plan)

---

**Note**: This setup guide assumes you're using the default Claude 3 Sonnet model. Adjust the configuration if you're using a different model or have specific requirements.
