from fastapi import FastAPI
from pydantic import BaseModel
import requests
import time
import pandas as pd
from fastapi.responses import JSONResponse
from typing import List

app = FastAPI(title="Reddit Scraper API")

CLIENT_ID = "hKwEDHWZQubbyqEWOwTdwQ"
CLIENT_SECRET = "iwHyvyvfpTW5ss1YsczTNGNrnkQ2Ag"
USER_AGENT = "myapp:reddit_fetcher:0.1 (by /u/Legitimate-Cut-5377)"

auth = requests.auth.HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)
data = {"grant_type": "client_credentials"}
headers = {"User-Agent": USER_AGENT}

res = requests.post("https://www.reddit.com/api/v1/access_token",
                    auth=auth, data=data, headers=headers)
token = res.json()["access_token"]
headers["Authorization"] = f"bearer {token}"


class ScrapeRequest(BaseModel):
    subreddits: List[str]
    num_posts: int = 10
    num_comments: int = 5


def get_subreddit_hot(subreddit, num_posts: int):
    url = f"https://oauth.reddit.com/r/{subreddit}/hot?limit={num_posts}"
    res = requests.get(url, headers=headers)
    posts = res.json()["data"]["children"]
    result = []
    for post in posts:
        data = post["data"]
        result.append({
            "post_id": data["id"],
            "title": data["title"],
            "score": data["score"],
            "author": data["author"],
            "num_comments": data["num_comments"],
            "subreddit": subreddit
        })
    return result


def get_post_comments(post_id, subreddit, num_comments: int):
    url = f"https://oauth.reddit.com/r/{subreddit}/comments/{post_id}?limit={num_comments}"
    res = requests.get(url, headers=headers)
    comments = res.json()[1]["data"]["children"]
    result = []
    for comment in comments:
        if comment["kind"] == "t1":
            data = comment["data"]
            result.append({
                "post_id": post_id,
                "comment_author": data["author"],
                "comment_body": data["body"],
                "comment_score": data["score"]
            })
    return result


def get_subreddit_info(subreddit):
    url = f"https://oauth.reddit.com/r/{subreddit}/about"
    res = requests.get(url, headers=headers)
    data = res.json()["data"]
    return {
        "subreddit": subreddit,
        "title": data["title"],
        "subscribers": data["subscribers"],
        "active_users": data.get("active_user_count", 0),
        "description": data["public_description"]
    }


def get_user_info(username):
    url = f"https://oauth.reddit.com/user/{username}/about"
    try:
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        data = res.json().get("data")
        if not data:
            return {"username": username, "created_utc": None, "link_karma": None, "comment_karma": None}
        return {
            "username": data.get("name"),
            "created_utc": data.get("created_utc"),
            "link_karma": data.get("link_karma"),
            "comment_karma": data.get("comment_karma")
        }
    except requests.exceptions.RequestException:
        return {"username": username, "created_utc": None, "link_karma": None, "comment_karma": None}


@app.post("/scrape")
def scrape_reddit(request: ScrapeRequest):
    all_subreddit_info, all_posts, all_comments, all_users = [], [], [], []

    for subreddit in request.subreddits:
        sub_info = get_subreddit_info(subreddit)
        all_subreddit_info.append(sub_info)

        hot_posts = get_subreddit_hot(subreddit, num_posts=request.num_posts)
        all_posts.extend(hot_posts)

        for post in hot_posts:
            user_info = get_user_info(post["author"])
            all_users.append(user_info)

            comments = get_post_comments(post["post_id"], subreddit, num_comments=request.num_comments)
            all_comments.extend(comments)
            time.sleep(1)

    filename = "reddit_data.xlsx"
    with pd.ExcelWriter(filename) as writer:
        pd.DataFrame(all_subreddit_info).to_excel(writer, sheet_name="Subreddits", index=False)
        pd.DataFrame(all_posts).to_excel(writer, sheet_name="Posts", index=False)
        pd.DataFrame(all_comments).to_excel(writer, sheet_name="Comments", index=False)
        pd.DataFrame(all_users).to_excel(writer, sheet_name="Users", index=False)

    return JSONResponse(content={"status": "success", "message": f"Data saved to {filename}"})



# uvicorn reddit_app:app --reload