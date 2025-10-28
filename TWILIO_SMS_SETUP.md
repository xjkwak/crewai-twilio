# Twilio SMS Webhook Setup Guide

This guide explains how to set up and use the Twilio SMS webhook to receive questions via SMS and respond with AI-powered answers.

## Overview

The `/sms` endpoint receives incoming SMS messages from Twilio, processes them through your Q&A agent powered by CrewAI, and sends the answer back to the user via SMS.

## Prerequisites

1. A Twilio account (sign up at https://www.twilio.com)
2. A Twilio phone number with SMS capabilities
3. A publicly accessible server or ngrok for local development

## Installation

1. Install the new dependencies:

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install twilio python-multipart
```

## Configuration

### 1. Start Your FastAPI Server

Start your server on a publicly accessible URL:

```bash
# For production
python -m latest_ai_development.api

# Or using the script
start_api
```

For local development, use ngrok to create a public URL:

```bash
ngrok http 8000
```

This will give you a URL like `https://abc123.ngrok.io`

### 2. Configure Twilio Webhook

1. Log in to your Twilio Console
2. Go to Phone Numbers → Manage → Active Numbers
3. Click on your phone number
4. Scroll down to "Messaging Configuration"
5. Under "A MESSAGE COMES IN", configure:
   - **Webhook**: `https://your-domain.com/sms` (or your ngrok URL + `/sms`)
   - **HTTP Method**: POST
6. Click "Save"

## How It Works

### Flow Diagram

```
User sends SMS → Twilio → Your /sms endpoint → CrewAI Q&A Agent → Response → Twilio → User receives answer
```

### Request Format

When a user sends an SMS to your Twilio number, Twilio sends a POST request to your webhook with the following form data:

- `Body`: The text content of the SMS (the user's question)
- `From`: The sender's phone number
- `To`: Your Twilio phone number
- `MessageSid`: Unique message identifier

### Response Format

The endpoint returns TwiML (Twilio Markup Language) XML:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>Your AI-generated answer here</Message>
</Response>
```

## Example Usage

### User Experience

1. User sends SMS: "What is artificial intelligence?"
2. Your server receives and processes the question
3. User receives SMS response with the AI-generated answer

### Code Flow

```python
# 1. Receive SMS
Body = "What is artificial intelligence?"
From = "+1234567890"

# 2. Process through Q&A agent
crew_instance = LatestAiDevelopment()
answer = crew_instance.answer_question(Body)

# 3. Create TwiML response
resp = MessagingResponse()
resp.message(answer)

# 4. Return XML to Twilio
return Response(content=str(resp), media_type="application/xml")
```

## Testing

### 1. Test Locally Without SMS

You can test the endpoint with curl:

```bash
curl -X POST http://localhost:8000/sms \
  -d "Body=What is machine learning?" \
  -d "From=+1234567890"
```

Expected response:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>[AI-generated answer about machine learning]</Message>
</Response>
```

### 2. Test with Actual SMS

1. Send an SMS to your Twilio number
2. Check your server logs to see the incoming message
3. You should receive a response SMS with the answer

### 3. Monitor in Twilio Console

- Go to Monitor → Logs → Messaging
- View all incoming and outgoing messages
- Debug any webhook errors

## API Endpoint Details

### POST /sms

**Description**: Receives incoming SMS messages and responds with AI-generated answers

**Content-Type**: `application/x-www-form-urlencoded`

**Parameters** (form data):
- `Body` (required): The SMS message text
- `From` (required): Sender's phone number
- `MessageSid` (optional): Twilio message ID

**Response**:
- **Content-Type**: `application/xml`
- **Body**: TwiML response with the answer

**Status Codes**:
- 200: Success, answer generated and returned
- 500: Internal server error (still returns TwiML with error message)

## Advanced Features

### 1. Add Logging

Enhance the logging in `api.py`:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/sms")
async def sms_webhook(Body: str = Form(...), From: str = Form(...)):
    logger.info(f"Received SMS from {From}: {Body}")
    # ... rest of the code
```

### 2. Store Conversation History

Add a database to track conversations:

```python
# Store in database
conversation = {
    "phone_number": From,
    "question": Body,
    "answer": answer,
    "timestamp": datetime.now()
}
# Save to your database
```

### 3. Rate Limiting

Prevent spam by limiting requests per phone number:

```python
from fastapi import Depends
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/sms")
@limiter.limit("5/minute")
async def sms_webhook(...):
    # Your code
```

### 4. Handle Long Responses

Twilio SMS has a 1600 character limit. Handle long responses:

```python
MAX_SMS_LENGTH = 1600

if len(answer) > MAX_SMS_LENGTH:
    answer = answer[:MAX_SMS_LENGTH-50] + "... (truncated for SMS)"
```

## Troubleshooting

### Issue: Not receiving responses

**Check:**
1. Server is running and accessible
2. Webhook URL is correctly configured in Twilio
3. Check server logs for errors
4. Verify Twilio credentials and phone number

### Issue: Timeout errors

**Solution:**
- Twilio expects a response within 15 seconds
- If your Q&A agent takes longer, consider:
  - Immediately responding with "Processing your question..."
  - Using async tasks with webhook callbacks
  - Optimizing your agent's processing time

### Issue: Import errors

**Solution:**
```bash
# Reinstall dependencies
uv sync

# Or
pip install twilio python-multipart
```

### Issue: Form data not parsing

**Solution:**
- Ensure `python-multipart` is installed
- Verify Twilio is sending POST requests with `application/x-www-form-urlencoded`

## Security Considerations

### 1. Validate Twilio Requests

Add signature validation to ensure requests come from Twilio:

```python
from twilio.request_validator import RequestValidator
from fastapi import Request, HTTPException

TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

@app.post("/sms")
async def sms_webhook(request: Request, Body: str = Form(...), From: str = Form(...)):
    # Get request data
    validator = RequestValidator(TWILIO_AUTH_TOKEN)
    url = str(request.url)
    form_data = await request.form()
    signature = request.headers.get("X-Twilio-Signature", "")
    
    # Validate
    if not validator.validate(url, form_data, signature):
        raise HTTPException(status_code=403, detail="Invalid request signature")
    
    # Process request...
```

### 2. Environment Variables

Store sensitive data in environment variables:

```bash
# .env file
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_twilio_number
```

### 3. Rate Limiting

Implement rate limiting to prevent abuse (see Advanced Features above)

## Cost Considerations

- **Twilio Pricing**: Check current SMS pricing at https://www.twilio.com/sms/pricing
- **Typical costs**:
  - Incoming SMS: ~$0.0075 per message
  - Outgoing SMS: ~$0.0079 per message (US)
  - Prices vary by country

- **OpenAI API**: Your Q&A agent uses OpenAI, which has its own costs
  - Monitor usage in OpenAI dashboard
  - Consider implementing message limits per user

## Additional Resources

- [Twilio SMS Webhook Documentation](https://www.twilio.com/docs/sms/tutorials/how-to-receive-and-reply-python)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [CrewAI Documentation](https://docs.crewai.com/)
- [TwiML Reference](https://www.twilio.com/docs/sms/twiml)

## Support

For issues or questions:
1. Check the Twilio Console logs
2. Review server logs (`print` statements in the code)
3. Test the `/ask` endpoint directly to isolate agent issues
4. Use the `/health` endpoint to verify server status

