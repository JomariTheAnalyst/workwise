from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import asyncio
import json
import uuid
import aiohttp
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import subprocess

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Shadow AI Coding Agent")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Connection manager for WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

# Models
class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    model: Optional[str] = None
    provider: Optional[str] = None

class ChatSession(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    message_count: int = 0

class Settings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    openrouter_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    default_provider: str = "openrouter"
    default_model: str = "anthropic/claude-3.5-sonnet"
    system_message: str = "You are Shadow, an AI coding assistant. Help users with code, debugging, and development tasks."
    max_tokens: int = 4000
    temperature: float = 0.7

class FileOperationRequest(BaseModel):
    path: str
    operation: str  # 'read', 'write', 'list', 'delete', 'create'
    content: Optional[str] = None

class TerminalRequest(BaseModel):
    command: str
    session_id: str

# LLM Integration Classes
class OpenRouterClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
        
    async def create_chat_completion(self, messages: List[Dict], model: str, stream: bool = False, **kwargs):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://shadow-ai.dev",
            "X-Title": "Shadow AI Coding Agent"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "max_tokens": kwargs.get("max_tokens", 4000),
            "temperature": kwargs.get("temperature", 0.7)
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/chat/completions", 
                                   headers=headers, json=data) as response:
                if stream:
                    async for chunk in response.content:
                        if chunk:
                            try:
                                chunk_str = chunk.decode('utf-8')
                                if chunk_str.startswith('data: '):
                                    chunk_str = chunk_str[6:]
                                if chunk_str.strip() and chunk_str != '[DONE]':
                                    yield chunk_str
                            except:
                                continue
                else:
                    result = await response.json()
                    yield result

class GeminiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com"
        
    async def create_chat_completion(self, messages: List[Dict], model: str, stream: bool = False, **kwargs):
        headers = {
            "Content-Type": "application/json",
        }
        
        # Convert OpenAI format to Gemini format
        parts = []
        for msg in messages:
            parts.append({"text": msg["content"]})
            
        data = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "maxOutputTokens": kwargs.get("max_tokens", 4000),
                "temperature": kwargs.get("temperature", 0.7)
            }
        }
        
        url = f"{self.base_url}/v1beta/models/{model}:generateContent?key={self.api_key}"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data) as response:
                result = await response.json()
                if "candidates" in result and result["candidates"]:
                    content = result["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "choices": [{
                            "message": {"content": content}
                        }]
                    }
                return {"error": "No response from Gemini"}

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Shadow AI Coding Agent API"}

@api_router.post("/settings")
async def save_settings(settings: Settings):
    try:
        # Save settings to database
        settings_dict = settings.dict()
        await db.settings.replace_one(
            {"id": "default"}, 
            {**settings_dict, "id": "default"}, 
            upsert=True
        )
        return {"status": "success", "message": "Settings saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings")
async def get_settings():
    try:
        settings = await db.settings.find_one({"id": "default"}, {"_id": 0})
        if not settings:
            # Return default settings
            default_settings = Settings()
            return default_settings.dict()
        return settings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/sessions")
async def get_sessions():
    try:
        sessions = await db.chat_sessions.find({}, {"_id": 0}).sort("updated_at", -1).to_list(50)
        return [ChatSession(**session) for session in sessions]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/sessions")
async def create_session():
    try:
        session = ChatSession(title="New Chat")
        await db.chat_sessions.insert_one(session.dict())
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/sessions/{session_id}/messages")
async def get_messages(session_id: str):
    try:
        messages = await db.chat_messages.find(
            {"session_id": session_id}, {"_id": 0}
        ).sort("timestamp", 1).to_list(1000)
        return [ChatMessage(**msg) for msg in messages]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/chat")
async def chat_completion(request: Dict[str, Any]):
    try:
        session_id = request.get("session_id")
        message = request.get("message")
        
        # Get settings
        settings = await db.settings.find_one({"id": "default"}, {"_id": 0})
        if not settings:
            settings = Settings().dict()
            
        provider = request.get("provider", settings.get("default_provider", "openrouter"))
        model = request.get("model", settings.get("default_model", "anthropic/claude-3.5-sonnet"))
        
        # Save user message
        user_message = ChatMessage(
            session_id=session_id,
            role="user",
            content=message
        )
        await db.chat_messages.insert_one(user_message.dict())
        
        # Get conversation history
        history = await db.chat_messages.find(
            {"session_id": session_id}, {"_id": 0}
        ).sort("timestamp", 1).to_list(100)
        
        messages = []
        # Add system message
        if settings.get("system_message"):
            messages.append({"role": "system", "content": settings["system_message"]})
            
        # Add conversation history
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Generate response
        if provider == "openrouter":
            client = OpenRouterClient(settings.get("openrouter_api_key"))
            response_gen = client.create_chat_completion(
                messages=messages,
                model=model,
                max_tokens=settings.get("max_tokens", 4000),
                temperature=settings.get("temperature", 0.7)
            )
            
            # Get the first (and only) response from the async generator
            response = None
            async for resp in response_gen:
                response = resp
                break
            
            if response and "choices" in response and response["choices"]:
                assistant_content = response["choices"][0]["message"]["content"]
            else:
                assistant_content = "Sorry, I couldn't generate a response."
                
        elif provider == "gemini":
            client = GeminiClient(settings.get("gemini_api_key"))
            response = await client.create_chat_completion(
                messages=messages,
                model=model,
                max_tokens=settings.get("max_tokens", 4000),
                temperature=settings.get("temperature", 0.7)
            )
            
            if "choices" in response and response["choices"]:
                assistant_content = response["choices"][0]["message"]["content"]
            else:
                assistant_content = "Sorry, I couldn't generate a response."
        else:
            assistant_content = "Invalid provider selected."
        
        # Save assistant message
        assistant_message = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=assistant_content,
            model=model,
            provider=provider
        )
        await db.chat_messages.insert_one(assistant_message.dict())
        
        return {
            "message": assistant_message,
            "status": "success"
        }
        
    except Exception as e:
        logging.error(f"Chat completion error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/files")
async def file_operation(request: FileOperationRequest):
    try:
        if request.operation == "read":
            with open(request.path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {"content": content, "status": "success"}
            
        elif request.operation == "write":
            with open(request.path, 'w', encoding='utf-8') as f:
                f.write(request.content or "")
            return {"status": "success", "message": "File written successfully"}
            
        elif request.operation == "list":
            path = Path(request.path)
            if path.is_dir():
                items = []
                for item in path.iterdir():
                    items.append({
                        "name": item.name,
                        "path": str(item),
                        "is_dir": item.is_dir(),
                        "size": item.stat().st_size if not item.is_dir() else None
                    })
                return {"items": items, "status": "success"}
            else:
                return {"error": "Path is not a directory"}
                
        elif request.operation == "delete":
            path = Path(request.path)
            if path.exists():
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()
                return {"status": "success", "message": "File deleted successfully"}
            else:
                return {"error": "File not found"}
                
        elif request.operation == "create":
            path = Path(request.path)
            if request.content is not None:
                # Create file
                path.parent.mkdir(parents=True, exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(request.content)
            else:
                # Create directory
                path.mkdir(parents=True, exist_ok=True)
            return {"status": "success", "message": "Created successfully"}
            
        else:
            return {"error": "Invalid operation"}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/terminal")
async def execute_terminal_command(request: TerminalRequest):
    try:
        # Basic command execution (we'll enhance this with sandbox later)
        result = subprocess.run(
            request.command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return {
            "output": result.stdout,
            "error": result.stderr,
            "return_code": result.returncode,
            "status": "success"
        }
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out", "status": "error"}
    except Exception as e:
        return {"error": str(e), "status": "error"}

# WebSocket endpoint for real-time chat
@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Echo back for now - we'll implement streaming later
            response = {
                "type": "message",
                "data": f"Received: {message_data.get('message', '')}"
            }
            await manager.send_personal_message(json.dumps(response), websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()