from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag
from wexample_wex_addon_services_db.services.mysql.commands.db.connect import (
    mysql__db__connect,
)

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Return maria connection arguments string",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def maria__db__connect(
    context: ExecutionContext,
    service: AppService,
) -> str:
    return mysql__db__connect(context=context, service=service)
