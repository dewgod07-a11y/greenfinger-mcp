"""
tools/registry.py
13개 Tool을 FastMCP 인스턴스에 등록하는 공통 모듈 (server.py / main.py 공용)

PlayMCP 심사 요건
  - 모든 Tool에 annotations(readOnlyHint / destructiveHint / idempotentHint / openWorldHint) 명시
  - 모든 Tool description에 서비스명 "홈 가드닝 MCP" 포함 (문자열을 끊지 말 것)
"""

from __future__ import annotations

import inspect
from typing import Callable

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from tools.diagnosis import (
    diagnose_plant_disease,
    diagnose_plant_by_image,
    identify_plant_by_image,
)
from tools.design import (
    recommend_plants,
    design_garden_layout,
    get_plant_care_guide,
    get_seasonal_tips,
)
from tools.schedule import (
    create_garden_schedule,
    send_garden_reminder,
)
from tools.pots import recommend_pot_size, diagnose_pot_condition, manage_my_pots
from tools.materials import search_garden_materials

SERVICE_NAME = "홈 가드닝 MCP · 그린핑거"

# ── annotation 프리셋 ─────────────────────────────────────────────
# 자체 DB 조회: 상태 변경 없음, 같은 입력 → 같은 결과, 외부 시스템 호출 없음
_DB_LOOKUP = dict(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
# AI 분석(Claude API·이미지 URL 접근): 상태 변경 없음, 응답이 매번 달라질 수 있음, 외부 시스템 호출
_AI_ANALYSIS = dict(readOnlyHint=True, destructiveHint=False, idempotentHint=False, openWorldHint=True)

# (함수, 표시 제목, annotation 값)
_TOOLS: list[tuple[Callable, str, dict]] = [
    # 🔬 병해충 진단·식별
    (diagnose_plant_disease, "식물 병해충 진단(증상 텍스트)", _AI_ANALYSIS),
    (diagnose_plant_by_image, "식물 병해충 진단(사진)", _AI_ANALYSIS),
    (identify_plant_by_image, "식물 종 식별(사진)", _AI_ANALYSIS),
    # 🌱 식물 추천·정원 설계·관리 가이드
    (recommend_plants, "식물 추천", _DB_LOOKUP),
    (design_garden_layout, "정원 레이아웃 설계", _AI_ANALYSIS),
    (get_plant_care_guide, "식물 관리 가이드", _DB_LOOKUP),
    (get_seasonal_tips, "계절별 원예 팁", _DB_LOOKUP),
    # 📅 관리 일정·알림
    # 서버 내부 일정 이력에 새 레코드를 추가(쓰기), 삭제·덮어쓰기 없음, 호출마다 새 레코드 생성
    (create_garden_schedule, "식물 관리 일정 생성",
     dict(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False)),
    # 알림 문구만 만들어 반환(실제 발송은 카카오톡 MCP가 수행)
    (send_garden_reminder, "식물 관리 알림 문구 생성", _DB_LOOKUP),
    # 🪴 화분 관리
    (recommend_pot_size, "화분 사이즈 추천", _DB_LOOKUP),
    (diagnose_pot_condition, "화분 상태·분갈이 진단", _AI_ANALYSIS),
    # register(추가) / list(조회) / remove(삭제) — remove로 데이터 삭제 가능
    (manage_my_pots, "내 화분 등록·조회·삭제",
     dict(readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False)),
    # 🧰 원예 자재 안내
    (search_garden_materials, "원예 자재 안내", _DB_LOOKUP),
]


def _description(fn: Callable) -> str:
    doc = inspect.cleandoc(fn.__doc__ or "")
    return f"[{SERVICE_NAME}] {doc}"


def register_tools(mcp: FastMCP) -> None:
    for fn, title, hints in _TOOLS:
        mcp.tool(
            title=title,
            description=_description(fn),
            annotations=ToolAnnotations(title=title, **hints),
        )(fn)
