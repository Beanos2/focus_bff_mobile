from uuid import UUID
from datetime import datetime
from litestar import Controller, get, Request
from litestar.datastructures import State
from typing import Optional, Annotated
from litestar.params import QueryParameter
from app.services.report_service import orchestrate_session_reports, orchestrate_room_leaderboard, \
    orchestrate_room_graph
from app.domain.structs import SessionReportResponse, ReportFilters, LeaderboardItem, GraphItem
from app.dependencies.auth import provide_raw_token
from litestar.di import Provide

class SessionsReportsController(Controller):
    path = "/sessions"
    tags = ["Reportes"]

    dependencies = {"raw_token": Provide(provide_raw_token, sync_to_thread=False)}

    @get("/reports")
    async def get_reports(
        self, 
        request: Request,
        raw_token: str,
        state: State,
        limit: Annotated[int, QueryParameter()] = 50,
        sort_order: Annotated[str, QueryParameter()] = "desc",
        offset: Annotated[int, QueryParameter()] = 0,
        user_id: Annotated[Optional[UUID], QueryParameter()] = None,
        room_id: Annotated[Optional[UUID], QueryParameter()] = None,
        start_date: Annotated[Optional[datetime], QueryParameter()] = None,
        end_date: Annotated[Optional[datetime], QueryParameter()] = None
    ) -> SessionReportResponse:
        
        filters = ReportFilters(
            limit=limit,
            sort_order=sort_order,
            offset=offset,
            user_id=user_id,
            room_id=room_id,
            start_date=start_date,
            end_date=end_date
        )

        if isinstance(request.user, dict):
            logged_user_id = UUID(str(request.user.get("sub", request.user.get("id"))))
            user_role = request.user.get("role", "student")
        else:
            logged_user_id = UUID(str(request.user))
            user_role = "student"
            if isinstance(request.auth, dict):
                user_role = request.auth.get("role", "student")
            elif hasattr(request.auth, "extras"):
                user_role = request.auth.extras.get("role", "student")

        return await orchestrate_session_reports(
            http_client=state.http_client,
            filters=filters,
            raw_token=raw_token,
            logged_user_id=logged_user_id,
            user_role=user_role
        )

    @get("/{room_id:uuid}/leaderboard")
    async def get_room_leaderboard(
            self,
            request: Request,
            state: State,
            raw_token: str,
            room_id: UUID,
            limit: Annotated[int, QueryParameter()] = 10
    ) -> list[LeaderboardItem]:
        return await orchestrate_room_leaderboard(
            http_client=state.http_client,
            room_id=room_id,
            limit=limit,
            raw_token=raw_token
        )

    @get("/{room_id:uuid}/graph")
    async def get_room_graph(
            self,
            request: Request,
            state: State,
            raw_token: str,
            room_id: UUID,
            start_date: Annotated[datetime, QueryParameter()],
            end_date: Annotated[datetime, QueryParameter()]
    ) -> list[GraphItem]:
        return await orchestrate_room_graph(
            http_client=state.http_client,
            room_id=room_id,
            start_date=start_date,
            end_date=end_date,
            raw_token=raw_token
        )