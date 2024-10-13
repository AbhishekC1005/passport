from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(prefix="")

@router.get("/favicon.ico", tags=["favicon"], include_in_schema=False)
async def favicon():
    favicon = Path(__file__).parent / "favicon.png"
    return FileResponse(favicon)
