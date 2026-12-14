"""Tests for HTML page routes (landing, error, static assets)."""

from fastapi.testclient import TestClient


class TestLandingPage:
    """Tests for GET / (landing page)."""

    def test_landing_returns_html(self, client: TestClient) -> None:
        """Landing page returns 200 with HTML content type."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_landing_contains_app_name(self, client: TestClient) -> None:
        """Landing page renders the application name."""
        response = client.get("/")
        assert "Test API" in response.text


class TestErrorPage:
    """Tests for GET /error/{status_code}."""

    def test_error_404(self, client: TestClient) -> None:
        """404 error page renders correctly."""
        response = client.get("/error/404")
        assert response.status_code == 404
        assert "text/html" in response.headers["content-type"]
        assert "404" in response.text
        # Jinja2 auto-escapes the apostrophe to &#39;
        assert "looking for" in response.text

    def test_error_500(self, client: TestClient) -> None:
        """500 error page renders correctly."""
        response = client.get("/error/500")
        assert response.status_code == 500
        assert "500" in response.text

    def test_error_unknown_code(self, client: TestClient) -> None:
        """Unknown error code shows generic message."""
        response = client.get("/error/418")
        assert response.status_code == 418
        assert "418" in response.text


class TestStaticAssets:
    """Tests for static file serving."""

    def test_bulma_css_served(self, client: TestClient) -> None:
        """Bulma CSS is served from /vendor/css/bulma.min.css."""
        response = client.get("/vendor/css/bulma.min.css")
        assert response.status_code == 200
        assert "text/css" in response.headers["content-type"]

    def test_htmx_js_served(self, client: TestClient) -> None:
        """HTMX JS is served from /vendor/js/htmx.min.js."""
        response = client.get("/vendor/js/htmx.min.js")
        assert response.status_code == 200
        assert "javascript" in response.headers["content-type"]

    def test_app_css_served(self, client: TestClient) -> None:
        """Custom app CSS is served from /static/css/app.css."""
        response = client.get("/static/css/app.css")
        assert response.status_code == 200
        assert "text/css" in response.headers["content-type"]

    def test_logo_served(self, client: TestClient) -> None:
        """Logo is served from /static/img/logo.svg."""
        response = client.get("/static/img/logo.svg")
        assert response.status_code == 200

    def test_swagger_js_served(self, client: TestClient) -> None:
        """Swagger UI JS is served from /vendor/swagger/swagger-ui-bundle.js."""
        response = client.get("/vendor/swagger/swagger-ui-bundle.js")
        assert response.status_code == 200
        assert "javascript" in response.headers["content-type"]

    def test_swagger_css_served(self, client: TestClient) -> None:
        """Swagger UI CSS is served from /vendor/swagger/swagger-ui.css."""
        response = client.get("/vendor/swagger/swagger-ui.css")
        assert response.status_code == 200
        assert "text/css" in response.headers["content-type"]

    def test_redoc_js_served(self, client: TestClient) -> None:
        """ReDoc JS is served from /vendor/swagger/redoc.standalone.js."""
        response = client.get("/vendor/swagger/redoc.standalone.js")
        assert response.status_code == 200
        assert "javascript" in response.headers["content-type"]
