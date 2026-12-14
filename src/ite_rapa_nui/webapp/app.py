"""Application instance for uvicorn.

Entry point: uvicorn ite_rapa_nui.webapp.app:app
"""

from ite_rapa_nui.webapp.main import build_app

# Create application instance
app = build_app()

if __name__ == "__main__":
    import uvicorn

    from ite_rapa_nui.params.ite_rapa_nui_params import get_webapp_params

    params = get_webapp_params()
    uvicorn.run(
        "ite_rapa_nui.webapp.app:app",
        host=params.host,
        port=params.port,
        reload=params.debug,
    )
