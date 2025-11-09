from fastapi import FastAPI
from pydantic import BaseModel
import instaloader

app = FastAPI()

L = instaloader.Instaloader()
L.load_session_from_file(username=None, filename="session.pkl")

class UsernameList(BaseModel):
    usernames: list[str]

class HashtagList(BaseModel):
    hashtags: list[str]


@app.post("/profiles_bulk")
def get_profiles_bulk(data: UsernameList):
    results = []

    for username in data.usernames:
        try:
            profile = instaloader.Profile.from_username(L.context, username)
            results.append({
                "username": profile.username,
                "fullname": profile.full_name,
                "followers": profile.followers,
                "following": profile.followees,
                "bio": profile.biography,
                "posts": profile.mediacount,
                "profile_pic_url": profile.profile_pic_url,
            })
        except Exception as e:
            results.append({"username": username, "error": str(e)})

    return {"status": "success", "profiles": results}


@app.post("/hashtags_bulk")
def hashtags_bulk(req: HashtagList):
    L = instaloader.Instaloader()
    response = {"status": "success", "hashtags": []}

    try:

        for hashtag in req.hashtags:
            try:
                tag = instaloader.Hashtag.from_name(L.context, hashtag)
                posts = []
                for post in tag.get_posts():
                    posts.append({
                        "Hashtag": hashtag,
                        "Username": post.owner_username,
                        "Caption": post.caption,
                        "Likes": post.likes,
                        "Image_URL": post.url,
                        "Shortcode": post.shortcode
                    })
                    if len(posts) >= 3:  
                        break
                response["hashtags"].append({"hashtag": hashtag, "data": posts})
            except Exception as e:
                response["hashtags"].append({"hashtag": hashtag, "error": str(e)})

        return response

    except Exception as e:
        return {"status": "error", "message": str(e)}
@app.post("/tagged_bulk")
def get_tagged_bulk(data: UsernameList):
    results = []

    for username in data.usernames:
        try:
            profile = instaloader.Profile.from_username(L.context, username)
            tagged_posts = []
            for post in profile.get_tagged_posts():
                tagged_posts.append({
                    "username": post.owner_username,
                    "caption": post.caption,
                    "likes": post.likes,
                    "image_url": post.url
                })
                if len(tagged_posts) >= 3:
                    break
            results.append({"username": username, "tagged_posts": tagged_posts})
        except Exception as e:
            results.append({"username": username, "error": str(e)})

    return {"status": "success", "tagged": results}
