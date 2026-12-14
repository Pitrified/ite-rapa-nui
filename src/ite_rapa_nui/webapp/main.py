"""FastAPI application factory for ite_rapa_nui."""

from fastapi import FastAPI
from fastapi_tools import create_app

from ite_rapa_nui.params.ite_rapa_nui_params import get_ite_rapa_nui_paths
from ite_rapa_nui.params.ite_rapa_nui_params import get_webapp_params
from ite_rapa_nui.webapp.routers.pages_router import router as pages_router


def build_app() -> FastAPI:
    """Build the FastAPI application using fastapi-tools.

    Returns:
        Configured FastAPI application instance.
    """
    params = get_webapp_params()
    config = params.to_config()
    paths = get_ite_rapa_nui_paths()

    return create_app(
        config=config,
        extra_routers=[pages_router],
        static_dir=paths.static_fol,
        templates_dir=paths.templates_fol,
    )
