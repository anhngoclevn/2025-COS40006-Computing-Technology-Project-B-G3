import os

import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.middleware.cors import CORSMiddleware

from app import create_app
from app.routes.tts_routes import asgi_routes
from starlette.routing import Mount

flask_app = create_app()

# Wrap Flask app with WSGIMiddleware first
wsgi_wrapped_app = WSGIMiddleware(flask_app)

cors_whitelist = os.environ.get(
    "CORS_ALLOW_ORIGINS",
    "http://127.0.0.1:5500,http://127.0.0.1:5501,http://localhost:5173,http://127.0.0.1:5173,http://localhost:8080,http://127.0.0.1:8080",
).split(",")

middleware = [
    Middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in cors_whitelist if origin.strip()],
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        allow_credentials=True,
    )
]

app = Starlette(routes=asgi_routes, middleware=middleware)
# Mount the WSGI app at the root
app.routes.append(Mount("", wsgi_wrapped_app))

if __name__ == "__main__":
    host = os.environ.get("APP_HOST", "127.0.0.1")
    port = int(os.environ.get("APP_PORT", "5000"))
    reload = os.environ.get("UVICORN_RELOAD", "true").lower() == "true"
    uvicorn.run("main:app", host=host, port=port, reload=reload)