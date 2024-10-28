from fastapi import APIRouter, File, UploadFile

router = APIRouter()

@router.post("/health", tags=["health"], include_in_schema=False)
@router.post("/health/", tags=["health"], include_in_schema=False)
@router.get("/health", tags=["health"], include_in_schema=False)
@router.get("/health/", tags=["health"], include_in_schema=False)
async def health_check():
    return {"status": "OK"}
