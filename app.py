import os
import shutil
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from Agent.V1.langgraph.graph import run_graph
#USING BACKEND
app = FastAPI(title="Data Descriptor Agent API")

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory to store uploaded files
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Mount static files (the current directory) to serve CSS and JS
# We mount it at /static to avoid conflicts with the root / route
app.mount("/assets", StaticFiles(directory="."), name="assets")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only Excel files (.xlsx, .xls) are allowed.")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    try:
        # Save the uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Run the LangGraph agent
        # Note: This is synchronous/blocking in this simple implementation
        # For long-running tasks, consider BackgroundTasks or WebSockets for progress updates
        output_path = run_graph(file_path)
        
        # Read the generated JSON report
        with open(output_path, "r", encoding="utf-8") as f:
            report_data = json.load(f)
        
        # Cleanup uploaded file and generated JSON (optional, but good practice)
        # os.remove(file_path)
        # os.remove(output_path)
        
        return report_data

    except Exception as e:
        print(f"Error processing file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
