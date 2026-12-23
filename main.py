"""
홈 가드닝 MCP Server for Kakao PlayMCP
클라우드 배포용 진입점 (uvicorn main:app 으로 실행)
"""

import os
from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from tools.registry import register_tools

# ── MCP 서버 인스턴스 ─────────────────────────────────────────────
mcp = FastMCP(
    name="home-gardening-mcp",
    instructions=(
        "홈 가드닝을 위한 AI 도우미 — 식물 병해충 진단, 식물 추천, "
        "정원 레이아웃 설계, 화분 사이즈 추천·관리, 관리 일정·알림, "
        "원예 자재 안내를 제공합니다."
    ),
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000)),
    stateless_http=True,
)


# ── Health check (PlayMCP 연결 확인용) ────────────────────────────
@mcp.custom_route("/", methods=["GET"])
async def root(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "service": "home-gardening-mcp"})


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


# ── Tool 등록 (13개, annotations·서비스명 description 포함) ─────────
register_tools(mcp)

# ── ASGI app (uvicorn main:app 으로 실행) ─────────────────────────
app = mcp.streamable_http_app()

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
