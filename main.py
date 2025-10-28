from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional
import asyncio
from contextlib import asynccontextmanager

from config import Config
from swagger_parser import SwaggerParser
from api_client import APIClient
from llm_agent import LLMAgent

# Global variables for the agent
swagger_parser = None
api_client = None
llm_agent = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global swagger_parser, api_client, llm_agent
    
    try:
        # Initialize Swagger parser
        swagger_parser = SwaggerParser(Config.ACCOUNT_SERVICE_BASE_URL + "/swagger.json")
        await swagger_parser.load_swagger_spec()
        
        # Initialize API client
        api_client = APIClient(Config.ACCOUNT_SERVICE_BASE_URL, swagger_parser)
        
        # Initialize LLM agent
        llm_agent = LLMAgent(
            Config.AWS_ACCESS_KEY_ID, 
            Config.AWS_SECRET_ACCESS_KEY, 
            Config.AWS_REGION, 
            Config.BEDROCK_MODEL_ID, 
            swagger_parser, 
            api_client
        )
        
        print("✅ Account Management Chatbot initialized successfully!")
        print(f"📡 Connected to API at: {Config.ACCOUNT_SERVICE_BASE_URL}")
        print(f"🔧 Available operations: {len(swagger_parser.get_all_operations())}")
        
    except Exception as e:
        print(f"❌ Failed to initialize: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    if api_client:
        await api_client.close()

app = FastAPI(
    title="Account Management Chatbot",
    description="An intelligent chatbot that can interact with account management APIs",
    version="1.0.0",
    lifespan=lifespan
)

# Templates
templates = Jinja2Templates(directory="templates")

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    success: bool

@app.get("/", response_class=HTMLResponse)
async def chat_interface(request: Request):
    """Serve the chat interface"""
    return templates.TemplateResponse("chat.html", {"request": request})

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage):
    """Handle chat messages"""
    if not llm_agent:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        response = await llm_agent.process_user_input(chat_message.message)
        return ChatResponse(
            response=response,
            session_id=chat_message.session_id or "default",
            success=True
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.get("/operations")
async def get_available_operations():
    """Get list of available API operations"""
    if not llm_agent:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    return {
        "operations": llm_agent.get_available_operations(),
        "total": len(llm_agent.get_available_operations())
    }

@app.get("/plan")
async def get_current_plan():
    """Get the current execution plan"""
    if not llm_agent:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    plan = llm_agent.get_current_plan()
    if plan:
        return plan
    else:
        return {"message": "No current plan available"}

@app.post("/reset")
async def reset_conversation():
    """Reset the conversation history"""
    if not llm_agent:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    llm_agent.reset_conversation()
    return {"message": "Conversation reset successfully"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "api_connected": api_client is not None,
        "llm_ready": llm_agent is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=Config.PORT)
