# Quick Start: Twilio SMS Integration

Get your SMS webhook up and running in 5 minutes!

## 1️⃣ Install Dependencies

```bash
uv sync
```

This installs:
- `twilio` - For TwiML responses
- `python-multipart` - For handling form data from Twilio

## 2️⃣ Start Your Server

```bash
python -m latest_ai_development.api
```

Server runs on `http://localhost:8000`

## 3️⃣ Test Locally (Optional)

Before connecting to Twilio, test the webhook:

```bash
python test_sms_webhook.py
```

Or test manually with curl:

```bash
curl -X POST http://localhost:8000/sms \
  -d "Body=What is AI?" \
  -d "From=+1234567890"
```

## 4️⃣ Expose to Internet

### For Development (using ngrok)

```bash
# Install ngrok if you don't have it
brew install ngrok  # macOS
# or download from https://ngrok.com

# Start ngrok
ngrok http 8000
```

Copy the `https://` URL (e.g., `https://abc123.ngrok.io`)

### For Production

Deploy to a cloud provider:
- Railway
- Render
- Heroku
- AWS/GCP/Azure

## 5️⃣ Configure Twilio

1. Go to [Twilio Console](https://console.twilio.com)
2. Navigate to: **Phone Numbers → Manage → Active Numbers**
3. Click your phone number
4. Scroll to **Messaging Configuration**
5. Under **"A MESSAGE COMES IN"**:
   - Webhook: `https://your-domain.com/sms`
   - HTTP Method: **POST**
6. Click **Save**

## 6️⃣ Test with Real SMS

Send an SMS to your Twilio number:
```
"What is artificial intelligence?"
```

You should receive an AI-generated response! 🎉

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sms` | POST | Receive SMS, return AI answer |
| `/ask` | GET | Ask questions via HTTP |
| `/health` | GET | Health check |
| `/docs` | GET | Interactive API docs |

## Troubleshooting

**Problem**: Not receiving SMS responses

**Solutions**:
1. Check server is running: `curl http://localhost:8000/health`
2. Verify ngrok is running (for local dev)
3. Check Twilio webhook URL is correct
4. View logs in Twilio Console: **Monitor → Logs → Messaging**
5. Check server logs for errors

**Problem**: Import errors

**Solution**:
```bash
uv sync
# or
pip install twilio python-multipart
```

**Problem**: Timeout

**Solution**: The Q&A agent might be slow. Check your OpenAI API key and quota.

## Next Steps

- 📖 Read [TWILIO_SMS_SETUP.md](./TWILIO_SMS_SETUP.md) for detailed documentation
- 🔒 Add request signature validation (security)
- 📊 Add conversation logging
- 🚦 Implement rate limiting
- 💾 Store chat history

## Example SMS Conversation

```
👤 User → Twilio: "What is machine learning?"

🤖 AI Bot → User: "Machine learning is a subset of 
artificial intelligence that enables computers to 
learn from data and improve their performance on 
tasks without being explicitly programmed..."
```

---

**Ready to go!** 🚀 Send an SMS to your Twilio number and watch the magic happen!

