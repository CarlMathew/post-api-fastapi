from fastapi import FastAPI
from . import models
from .database import engine
from .utils import hash
from .routers import posts, users, auth, votes
from fastapi.middleware.cors import CORSMiddleware


models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/test")
def hello_world():
    return "Hello Carlito. Be Okay! You'll find someone else."


app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(votes.router)
