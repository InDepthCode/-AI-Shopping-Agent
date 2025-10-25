import os
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from nlu import parse_command
from agent import handle_agent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        data = await ws.receive_json()
        command = parse_command(data.get("text", ""))
        await handle_agent(ws, command)
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await ws.send_json({"status": "error", "message": f"Server error: {str(e)}"})
        except:
            pass  # Connection might already be closed
    # Don't explicitly close - let the client handle it
