import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import tp_config
from routers import sentiment_router

app = FastAPI()

app.include_router(sentiment_router.router)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins= tp_config["CORS"]["ORIGINS"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=8000)
