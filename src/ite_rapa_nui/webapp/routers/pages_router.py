"""HTML page routes.

Serves server-rendered Jinja2 templates for the browser UI.
"""

from fastapi import APIRouter
from fastapi import Request
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["pages"])


@router.get(
    "/",
    response_class=HTMLResponse,
    include_in_schema=False,
)
async def landing(request: Request) -> HTMLResponse:
    """Render the public landing page.

    Args:
        request: Incoming request.

    Returns:
        Landing page HTML.
    """
    templates = request.app.state.templates
    return templates.TemplateResponse(
        request,
        "pages/landing.html",
        {"active_page": "landing"},
    )


@router.get(
    "/error/{status_code}",
    response_class=HTMLResponse,
    include_in_schema=False,
)
async def error_page(request: Request, status_code: int) -> HTMLResponse:
    """Render a generic error page.

    Args:
        request: Incoming request.
        status_code: HTTP status code to display.

    Returns:
        Error page HTML.
    """
    messages: dict[int, str] = {
        400: "Bad request.",
        401: "Authentication is required to access this page.",
        403: "You don't have permission to view this page.",
        404: "The page you're looking for doesn't exist.",
        500: "Something went wrong on our end.",
    }
    message = messages.get(status_code, "An unexpected error occurred.")

    templates = request.app.state.templates
    return templates.TemplateResponse(
        request,
        "pages/error.html",
        {
            "status_code": status_code,
            "message": message,
        },
        status_code=status_code,
    )
