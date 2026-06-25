from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
import sys
import threading
import time
import webbrowser

from db_manager import DatabaseManager
from main import run_daily_market_scan, seed_initial_watchlist

app = FastAPI(title="SMC Market Tracker API")

def get_base_path():
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

static_dir = os.path.join(get_base_path(), "frontend", "dist")
index_file = os.path.join(static_dir, "index.html")

# Ensure the static directory exists when not frozen
if not getattr(sys, 'frozen', False):
    os.makedirs(static_dir, exist_ok=True)

# Mount static files (serve assets under /assets)
app.mount("/assets", StaticFiles(directory=os.path.join(static_dir, "assets")), name="assets")

db = DatabaseManager()

# Pre-populate on startup
@app.on_event("startup")
def startup_event():
    seed_initial_watchlist(db)

# Models
class WatchlistItem(BaseModel):
    ticker: str
    asset_class: str

class ScanRequest(BaseModel):
    email: Optional[str] = None

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open(index_file, "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/watchlist")
def get_watchlist():
    return {"watchlist": db.get_watchlist()}

@app.post("/api/watchlist")
def add_watchlist_item(item: WatchlistItem):
    formatted_ticker = item.ticker.upper().strip()
    if item.asset_class == "Indian Stock (NSE)":
        if not formatted_ticker.endswith(".NS"):
            formatted_ticker = f"{formatted_ticker}.NS"
    elif item.asset_class == "Indian Stock (BSE)":
        if not formatted_ticker.endswith(".BO"):
            formatted_ticker = f"{formatted_ticker}.BO"
            
    success = db.add_ticker(formatted_ticker, item.asset_class)
    if success:
        return {"status": "success", "message": f"Added {formatted_ticker}"}
    else:
        raise HTTPException(status_code=400, detail="Ticker already exists.")

@app.delete("/api/watchlist/{ticker}")
def delete_watchlist_item(ticker: str):
    db.remove_ticker(ticker)
    return {"status": "success", "message": f"Removed {ticker}"}

@app.get("/api/signals")
def get_signals():
    df = db.get_signal_history()
    return df.to_dict(orient="records")

class SettingItem(BaseModel):
    key: str
    value: str

@app.get("/api/settings/{key}")
def get_setting(key: str):
    return {"value": db.get_setting(key)}

@app.post("/api/settings")
def set_setting(item: SettingItem):
    db.set_setting(item.key, item.value)
    return {"status": "success"}

@app.post("/api/scan")
def trigger_scan(req: ScanRequest):
    results = run_daily_market_scan(receiver_email=req.email)
    return {"status": "success", "signals_found": len(results)}

import webview
import socket

if __name__ == "__main__":
    def start_server():
        uvicorn.run(app, host="127.0.0.1", port=8000)
        
    def wait_for_port(port, host='127.0.0.1', timeout=15.0):
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with socket.create_connection((host, port), timeout=1):
                    return True
            except OSError:
                time.sleep(0.2)
        return False
        
    threading.Thread(target=start_server, daemon=True).start()
    
    # Wait until the server is actually ready to accept connections
    wait_for_port(8000)
    
    webview.create_window("SMC Tracker", "http://127.0.0.1:8000", width=1280, height=800)
    icon_path = os.path.join(get_base_path(), "icon.ico")
    webview.start(icon=icon_path)
