from fastapi import FastAPI
from pydantic import BaseModel
import requests
import re

app = FastAPI()

API_KEY = "AIzaSyAaoP_Lw-aVNNGDQL_Q8-408S_heJcehDc" 

class VideoRequest(BaseModel):
    video_url: str

@app.post("/youtube/details")
def get_video_details(request: VideoRequest):
    try:
        match = re.search(r"v=([a-zA-Z0-9_-]+)", request.video_url)
        if not match:
            return {"status": "error", "message": "Invalid YouTube URL"}
        
        video_id = match.group(1)

        url = "https://www.googleapis.com/youtube/v3/videos"
        params = {
            "part": "snippet,statistics,contentDetails",
            "id": video_id,
            "key": API_KEY
        }
        response = requests.get(url, params=params)
        data = response.json()

        if "items" not in data or not data["items"]:
            return {"status": "error", "message": "Video not found"}

        video = data["items"][0]
        snippet = video["snippet"]
        stats = video["statistics"]

        video_details = {
            "title": snippet["title"],
            "channel": snippet["channelTitle"],
            "published_at": snippet["publishedAt"],
            "description": snippet.get("description", "No description"),
            "tags": snippet.get("tags", []),
            "view_count": stats.get("viewCount", 0),
            "like_count": stats.get("likeCount", 0),
            "favorite_count": stats.get("favoriteCount", 0),
            "comment_count": stats.get("commentCount", 0)
           
        }

        return {"status": "success", "video_details": video_details}

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
class VideoRequest(BaseModel):
    video_url: str
    max_results: int = 10

@app.post("/youtube/comments")
def get_comments(request: VideoRequest):
    try:
        match = re.search(r"v=([a-zA-Z0-9_-]+)", request.video_url)
        if not match:
            return {"status": "error", "message": "Invalid YouTube URL"}
        
        video_id = match.group(1)
        url = "https://www.googleapis.com/youtube/v3/commentThreads"
        params = {
            "part": "snippet",
            "videoId": video_id,
            "maxResults": request.max_results,
            "key": API_KEY
        }

        response = requests.get(url, params=params)
        data = response.json()

        comments = []
        for item in data.get("items", []):
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "author": snippet["authorDisplayName"],
                "comment": snippet["textDisplay"],
                "likes": snippet["likeCount"]
            })

        return {"status": "success", "comments": comments}

    except Exception as e:
        return {"status": "error", "message": str(e)}
