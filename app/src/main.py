import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from config import tp_config, cert_path, key_path
from routers import sentiment_router, passport_router, health_router, favicon_router, docs_router, create_issue_router, image_fault_router
from middleware.jwt_middleware import JWTMiddleware
from prometheus_fastapi_instrumentator import Instrumentator


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Tenancy Passport API",
        version="0.0.1",
        summary="Tenancy Passport API, empowering efficiency",
        description="Tenancy Passport API.",
        routes=app.routes,
    )
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    app.openapi_schema = openapi_schema
    return app.openapi_schema

tags_metadata = [
    {
        "name": "health",
        "description": "Health Checking Endpoint.",
    },
    {
        "name": "passport",
        "description": "Operations related to passport processing.",
    },
    {
        "name": "sentiment",
        "description": "Operations related to sentiment analysis.",
    }
]

app = FastAPI(title="Tenancy Passport AI", favicon="/favicon.ico",  docs_url="/docs", redoc_url="/redoc", openapi_tags=tags_metadata)

app.openapi = custom_openapi

app.add_middleware(JWTMiddleware)

app.include_router(health_router.router)
app.include_router(create_issue_router.router)
app.include_router(passport_router.router)
app.include_router(sentiment_router.router)
app.include_router(image_fault_router.router)
app.include_router(favicon_router.router)

app.include_router(docs_router.router)


instrumentator = Instrumentator(
    excluded_handlers=["/metrics", "/health"],
)

# Add Prometheus middleware
instrumentator.instrument(app).expose(app)
# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins= tp_config["CORS"]["ORIGINS"], 
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == '__main__':
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        ssl_keyfile=str(key_path),
        ssl_certfile=str(cert_path)
    )
