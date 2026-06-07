from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_app.response.abstract_response import AbstractResponse
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Open an interactive MySQL CLI in the container",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        EffectTag.SUBPROCESS_SPAWN,
        AudienceTag.HUMAN_ONLY,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mysql__db__go(
    context: ExecutionContext,
    service: AppService,
) -> AbstractResponse:
    from wexample_app.response.interactive_shell_command_response import (
        InteractiveShellCommandResponse,
    )

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    return InteractiveShellCommandResponse(
        kernel=context.kernel,
        content=[
            "docker",
            "exec",
            "-ti",
            container_name,
            "mysql",
            "--defaults-extra-file=/tmp/mysql.cnf",
        ],
    )
