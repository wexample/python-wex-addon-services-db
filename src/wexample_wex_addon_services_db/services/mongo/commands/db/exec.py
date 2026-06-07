from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.option import option
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_app.response.abstract_response import AbstractResponse
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@option(
    name="command",
    short_name="c",
    type=str,
    required=True,
    description="Mongo command to execute",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Execute a Mongo command in mongosh",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MONGO,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mongo__db__exec(
    context: ExecutionContext,
    service: AppService,
    command: str,
) -> AbstractResponse:
    from wexample_app.response.shell_command_response import ShellCommandResponse

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    return ShellCommandResponse(
        kernel=context.kernel,
        content=[
            "docker",
            "exec",
            container_name,
            "mongosh",
            "--quiet",
            "--eval",
            command,
        ],
    )
