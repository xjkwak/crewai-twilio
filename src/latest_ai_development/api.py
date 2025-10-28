"""
FastAPI application for the Q&A agent endpoint.
"""
from fastapi import FastAPI, Query, HTTPException, Form
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from typing import Optional
import uvicorn
import os
from pathlib import Path
from dotenv import load_dotenv
from twilio.twiml.messaging_response import MessagingResponse

load_dotenv()

# Verify the key is loaded (for debugging)
if not os.getenv("OPENAI_API_KEY"):
    print("WARNING: OPENAI_API_KEY not found in environment variables!")
    print(f"Attempted to load from: {env_path}")
    print(f"File exists: {env_path.exists()}")

from latest_ai_development.crew import LatestAiDevelopment

# Initialize FastAPI app
app = FastAPI(
    title="Q&A Agent API",
    description="API for interacting with the Q&A Agent powered by CrewAI",
    version="1.0.0"
)

# Response model
class QuestionResponse(BaseModel):
    query: str
    answer: str
    success: bool
    error: Optional[str] = None


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to the Q&A Agent API",
        "endpoints": {
            "/ask": "GET - Ask a question to the Q&A agent",
            "/sms": "POST - Twilio SMS webhook for receiving and responding to SMS messages",
            "/health": "GET - Health check endpoint",
            "/docs": "Swagger UI documentation",
            "/redoc": "ReDoc documentation"
        }
    }


@app.get("/ask", response_model=QuestionResponse)
async def ask_question(
    query: str = Query(..., description="The question you want to ask", min_length=1)
):
    """
    Ask a question to the Q&A agent.
    
    Args:
        query: The question to ask (required query parameter)
        
    Returns:
        JSON response with the answer from the Q&A agent
        
    Example:
        GET /ask?query=What is artificial intelligence?
    """
    try:
        # Create crew instance and get answer
        crew_instance = LatestAiDevelopment()
        answer = crew_instance.answer_question(query)
        
        return QuestionResponse(
            query=query,
            answer=answer,
            success=True
        )
        
    except Exception as e:
        # Log the error and return error response
        error_message = f"Error processing question: {str(e)}"
        return QuestionResponse(
            query=query,
            answer="",
            success=False,
            error=error_message
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Q&A Agent API"}


@app.post("/sms")
async def sms_webhook(
    Body: str = Form(...),
    From: str = Form(...),
    MessageSid: Optional[str] = Form(None)
):
    """
    Twilio SMS webhook endpoint.
    
    Receives incoming SMS messages, processes them through the Q&A agent,
    and responds with TwiML to send the answer back.
    
    Args:
        Body: The text content of the SMS message (the user's question)
        From: The phone number of the sender
        MessageSid: Unique identifier for the message (optional)
        
    Returns:
        TwiML response to send the answer back via SMS
        
    Example Twilio webhook configuration:
        POST https://your-domain.com/sms
    """
    try:
        # Log the incoming message
        print(f"Received SMS from {From}: {Body}")
        
        # Process the question through the Q&A agent
        crew_instance = LatestAiDevelopment()
        answer = crew_instance.answer_question(Body)
        
        # Create TwiML response
        resp = MessagingResponse()
        resp.message(answer)
        
        # Return TwiML as XML
        return Response(content=str(resp), media_type="application/xml")
        
    except Exception as e:
        # Log the error and send error message to user
        error_message = f"Sorry, I encountered an error processing your question: {str(e)}"
        print(f"Error processing SMS: {str(e)}")
        
        resp = MessagingResponse()
        resp.message("Sorry, I encountered an error processing your question. Please try again later.")
        
        return Response(content=str(resp), media_type="application/xml")


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """
    Start the FastAPI server.
    
    Args:
        host: Host to bind to (default: 0.0.0.0)
        port: Port to bind to (default: 8000)
    """
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server()

