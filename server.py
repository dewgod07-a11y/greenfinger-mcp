"""
🌱 홈 가드닝 MCP 서버 (Home Gardening MCP Server)
카카오 PlayMCP 등록용 메인 서버 파일 (로컬 stdio 실행용)

실행 방법:
  pip install -r requirements.txt
  python server.py
"""

from mcp.server.fastmcp import FastMCP
from tools.registry import register_tools

# ── MCP 서버 인스턴스 생성 ─────────────────────────────────────
mcp = FastMCP(
    name="홈 가드닝 MCP",
    instructions=(
        "식물 병해충 진단, 식물 추천, 정원 레이아웃 설계, 화분 사이즈 추천·관리, "
        "관리 일정·알림, 원예 자재 안내까지 — 홈가드닝을 지키는 AI 도구 모음입니다."
    ),
)

# ── Tool 등록 (13개, annotations·서비스명 description 포함) ─────
register_tools(mcp)


# ── 실행 ──────────────────────────────────────────────────────
if __name__ == "__main__":
    # 로컬 테스트: stdio 모드
    # 클라우드 배포: main.py의 streamable-http 앱 사용
    mcp.run(transport="stdio")
