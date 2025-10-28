# Q&A Agent API Usage Guide

This guide explains how to use the Q&A Agent API that was added to your CrewAI project.

## Overview

A new **Q&A Agent** has been added to your project that can answer questions via a FastAPI endpoint. The agent is configured to provide accurate, comprehensive, and helpful responses to user queries.

## Setup

### 1. Install Dependencies

First, install the new dependencies (FastAPI, Uvicorn, and Pydantic):

```bash
uv sync
```

Or if you're using pip:

```bash
pip install -e .
```

### 2. Start the API Server

You can start the API server in several ways:

#### Option A: Using the command line script
```bash
start_api
```

#### Option B: Using Python directly
```bash
python -m latest_ai_development.api
```

#### Option C: Using Uvicorn directly
```bash
uvicorn latest_ai_development.api:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000` by default.

## API Endpoints

### 1. Root Endpoint
**GET /** - API information and available endpoints

```bash
curl http://localhost:8000/
```

Response:
```json
{
  "message": "Welcome to the Q&A Agent API",
  "endpoints": {
    "/ask": "GET - Ask a question to the Q&A agent",
    "/docs": "Swagger UI documentation",
    "/redoc": "ReDoc documentation"
  }
}
```

### 2. Ask Question Endpoint
**GET /ask** - Submit a question to the Q&A agent

**Parameters:**
- `query` (required): The question you want to ask

**Example Requests:**

```bash
# Basic question
curl "http://localhost:8000/ask?query=What%20is%20artificial%20intelligence?"

# Another example
curl "http://localhost:8000/ask?query=Explain%20the%20difference%20between%20machine%20learning%20and%20deep%20learning"
```

**Response Format:**
```json
{
  "query": "What is artificial intelligence?",
  "answer": "Artificial intelligence (AI) is...",
  "success": true,
  "error": null
}
```

**Error Response:**
```json
{
  "query": "Your question",
  "answer": "",
  "success": false,
  "error": "Error processing question: [error details]"
}
```

### 3. Health Check Endpoint
**GET /health** - Check if the API is running

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "service": "Q&A Agent API"
}
```

## Interactive Documentation

FastAPI automatically generates interactive API documentation:

### Swagger UI
Visit: `http://localhost:8000/docs`

This provides an interactive interface where you can:
- View all available endpoints
- Test API calls directly from your browser
- See request/response schemas

### ReDoc
Visit: `http://localhost:8000/redoc`

This provides alternative API documentation with a clean, readable format.

## Usage Examples

### Python Example

```python
import requests

# Ask a question
response = requests.get(
    "http://localhost:8000/ask",
    params={"query": "What are the benefits of using CrewAI?"}
)

result = response.json()
print(f"Question: {result['query']}")
print(f"Answer: {result['answer']}")
print(f"Success: {result['success']}")
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

async function askQuestion(query) {
  try {
    const response = await axios.get('http://localhost:8000/ask', {
      params: { query }
    });
    
    console.log('Question:', response.data.query);
    console.log('Answer:', response.data.answer);
    console.log('Success:', response.data.success);
  } catch (error) {
    console.error('Error:', error.message);
  }
}

askQuestion('What is machine learning?');
```

### cURL Example with Special Characters

```bash
# Using URL encoding for spaces and special characters
curl "http://localhost:8000/ask?query=How%20does%20natural%20language%20processing%20work%3F"

# Or use quotes and let curl handle encoding
curl -G "http://localhost:8000/ask" --data-urlencode "query=How does natural language processing work?"
```

## Agent Configuration

The Q&A agent is configured in:
- **Agent Definition**: `src/latest_ai_development/config/agents.yaml`
- **Task Definition**: `src/latest_ai_development/config/tasks.yaml`
- **Crew Logic**: `src/latest_ai_development/crew.py`

You can customize the agent's behavior by modifying these configuration files.

## Architecture

```
┌─────────────────┐
│   FastAPI API   │
│  (api.py)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  LatestAI       │
│  Development    │
│  Crew           │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Q&A Agent     │
│  (qa_agent)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Q&A Task      │
│  (qa_task)      │
└─────────────────┘
```

## Troubleshooting

### Port Already in Use
If port 8000 is already in use, you can specify a different port:

```bash
uvicorn latest_ai_development.api:app --port 8080
```

### Dependencies Not Installed
Make sure all dependencies are installed:

```bash
uv sync
```

### Agent Taking Too Long
The Q&A agent uses LLMs which can take some time to respond. This is normal behavior. The first request might be slower as the model initializes.

## Next Steps

- Customize the Q&A agent in `agents.yaml` to better suit your needs
- Add authentication/authorization to the API endpoints
- Deploy the API to a cloud service (AWS, GCP, Azure, etc.)
- Add rate limiting and caching for production use
- Integrate with your frontend application

## Support

For issues or questions:
- Check the FastAPI documentation: https://fastapi.tiangolo.com/
- Check the CrewAI documentation: https://docs.crewai.com/

