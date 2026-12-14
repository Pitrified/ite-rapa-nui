"""API v1 main router aggregating all v1 routes."""

from fastapi import APIRouter
from fastapi_tools.schemas.common import MessageResponse

router = APIRouter(prefix="/api/v1", tags=["api-v1"])


@router.get(
    "/",
    summary="API v1 root",
    description="Returns API version information.",
)
async def api_root() -> MessageResponse:
    """Return API v1 root information.

    Returns:
        MessageResponse with API info.
    """
    return MessageResponse(message="Ite Rapa Nui API v1")


# To add more API routers as the application grows, import and include them here.
