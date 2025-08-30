from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Helper function to extract YouTube video ID with proper domain validation
def extract_youtube_id(url: str) -> Optional[str]:
    # Secure patterns that require protocol and anchor to domain boundaries
    patterns = [
        r'^https?://(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})(?:&.*)?$',
        r'^https?://(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})(?:\?.*)?$',
        r'^https?://(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})(?:\?.*)?$',
        r'^https?://(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})(?:\?.*)?$'
    ]
    
    for pattern in patterns:
        match = re.match(pattern, url.strip(), re.IGNORECASE)
        if match:
            return match.group(1)
    return None

# Models
class Track(BaseModel):
    url: str
    video_id: Optional[str] = None
    title: Optional[str] = None

class MixtapeCreate(BaseModel):
    recipient_name: Optional[str] = None
    tracks: List[Track]

class Mixtape(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    recipient_name: Optional[str] = None
    tracks: List[Track]
    created_at: datetime = Field(default_factory=lambda: datetime.now())

# Routes
@api_router.get("/")
async def root():
    return {"message": "Mixtape Radio API"}

@api_router.post("/mixtapes", response_model=Mixtape)
async def create_mixtape(mixtape_data: MixtapeCreate):
    # Process tracks and extract video IDs
    processed_tracks = []
    for track in mixtape_data.tracks:
        video_id = extract_youtube_id(track.url)
        if not video_id:
            raise HTTPException(status_code=400, detail=f"Invalid YouTube URL: {track.url}")
        
        processed_tracks.append(Track(
            url=track.url,
            video_id=video_id,
            title=track.title
        ))
    
    mixtape = Mixtape(
        recipient_name=mixtape_data.recipient_name,
        tracks=processed_tracks
    )
    
    # Convert datetime to ISO string for MongoDB
    mixtape_dict = mixtape.dict()
    mixtape_dict['created_at'] = mixtape_dict['created_at'].isoformat()
    
    await db.mixtapes.insert_one(mixtape_dict)
    return mixtape

@api_router.get("/mixtapes/{mixtape_id}", response_model=Mixtape)
async def get_mixtape(mixtape_id: str):
    mixtape_data = await db.mixtapes.find_one({"id": mixtape_id})
    if not mixtape_data:
        raise HTTPException(status_code=404, detail="Mixtape not found")
    
    # Convert ISO string back to datetime
    if isinstance(mixtape_data.get('created_at'), str):
        mixtape_data['created_at'] = datetime.fromisoformat(mixtape_data['created_at'])
    
    return Mixtape(**mixtape_data)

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