"""Run dashboard server (LAN-only, read-only)."""

import uvicorn

from src.config import Settings
from src.dashboard.app import create_app


def main() -> None:
    """Run FastAPI app bound to configured host/port."""
    settings = Settings()
    app = create_app(settings)
    port = settings.dashboard_port
    host = settings.dashboard_host
    print(f"Dashboard: http://localhost:{port}")
    if host == "0.0.0.0":
        print("LAN: use your machine's IP and this port (e.g. http://192.168.1.x:8080)")
    uvicorn.run(
        app,
        host=host,
        port=port,
    )


if __name__ == "__main__":
    main()
