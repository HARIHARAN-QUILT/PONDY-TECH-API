from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
from google_play_scraper import app as gplay_app, reviews, Sort

app_api = FastAPI()

class ScrapeRequest(BaseModel):
    app_id: str
    count: int = 100  

@app_api.post("/scrape_app_reviews/")
async def scrape_app_reviews(req: ScrapeRequest):
    """
    Scrape Google Play Store app info and reviews, return as JSON.
    """
    app_id = req.app_id
    count = req.count

    try:
        app_info_data = gplay_app(app_id, lang='en', country='us')

        columns_to_keep = [
            "title", "description", "summary", "score", "ratings", "reviews",
            "installs", "price", "currency", "developer", "inAppProductPrice",
            "genre", "contentRating", "version", "released", "updated",
            "appId", "url"
        ]
        app_info_filtered = {k: app_info_data.get(k) for k in columns_to_keep}

        # Fetch reviews
        all_reviews, _ = reviews(
            app_id,
            lang='en',
            country='us',
            sort=Sort.MOST_RELEVANT,
            count=count
        )

        reviews_list = []
        for r in all_reviews:
            reviews_list.append({
                "reviewId": r.get("reviewId"),
                "userName": r.get("userName"),
                "userImage": r.get("userImage"),
                "content": r.get("content"),
                "score": r.get("score"),
                "thumbsUpCount": r.get("thumbsUpCount"),
                "reviewCreatedVersion": r.get("reviewCreatedVersion"),
                "at": r.get("at").isoformat() if r.get("at") else None,
                "replyContent": r.get("replyContent"),
                "repliedAt": r.get("repliedAt").isoformat() if r.get("repliedAt") else None
            })

        return {
            "app_info": app_info_filtered,
            "reviews": reviews_list
        }

    except Exception as e:
        return {"error": f"An error occurred: {str(e)}"}


#Input
""" {
        "app_id": "com.whatsapp",
        "count": 20

 }
 """