from fastapi import APIRouter
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html

router = APIRouter()

@router.get("/docs", include_in_schema=False)
def overridden_swagger():
	return get_swagger_ui_html(openapi_url="/openapi.json", title="Tenancy Passport", swagger_favicon_url="/favicon.ico")

@router.get("/redoc", include_in_schema=False)
def overridden_redoc():
	return get_redoc_html(openapi_url="/openapi.json", title="Tenancy Passport", redoc_favicon_url="/favicon.ico")

