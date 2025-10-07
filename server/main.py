from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.websockets import WebSocket
import requests
import uvicorn
import json
import uuid
import os
from bot.Regular import replace_word_in_text


class Message_for_check(BaseModel):
    content: str


app = FastAPI()

origins = [
    "http://26.28.18.51",
    "http://26.28.18.51:8000",
    "http://localhost",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="server/static/css"), name="static")
app.mount("/static/svg", StaticFiles(directory="server/static/svg"), name="svg")
templates = Jinja2Templates(directory="server/templates")
messages = []

@app.get('/chat', response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='chat.html'
    )

@app.get('/dashboard', response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='dashboard.html'
    )

@app.get('/dashboard/mainpage', response_class=HTMLResponse)
async def dashboard_main(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='mainPage.html'
    )

@app.get('/dashboard/commandspage', response_class=HTMLResponse)
async def dashboard_main(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='commandsPage.html'
    )

@app.get('/dashboard/chatpage', response_class=HTMLResponse)
async def dashboard_main(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='chatPage.html'
    )

@app.get('/api/command/list')
async def command_list():
    with open('data/commands.json', 'r', encoding='utf-8') as fh:
        commands = json.load(fh)
    return commands

@app.get("/sounds/{sound_name}")
async def get_sound(sound_name: str):
    file_path = f"data/sounds/{sound_name}"  # папка с аудиофайлами
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg")
    return {"error": "Sound not found"}

@app.get("/smiles/{sound_name}")
async def get_sound(sound_name: str):
    file_path = f"data/smiles/{sound_name}"  # папка с аудиофайлами
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return {"error": "Sound not found"}

@app.post("/message/check")
async def check_message(content: Message_for_check):
    return_message = replace_word_in_text(content.content, before_bot=True)
    return return_message



class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        print('есть коннект')
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(data)
    except:
        manager.disconnect(websocket)


def bot_server(host, port):
    uvicorn.run(app, host=host, port=port)
