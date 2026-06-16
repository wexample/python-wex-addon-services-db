from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_app.response.boolean_response import BooleanResponse
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Check if mysql service is ready",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        DomainTag.SERVICE,
        EffectTag.IDEMPOTENT,
        EffectTag.READ_ONLY,
        EffectTag.SUBPROCESS_SPAWN,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mysql__service__ready(
    context: ExecutionContext,
    service: AppService,
) -> BooleanResponse:
    import subprocess

    from wexample_app.response.boolean_response import BooleanResponse

    svc_name = service.name
    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{svc_name}"

    user = runtime.search(f"service.{svc_name}.user").get_str_or_default("root")
    password = runtime.search(f"service.{svc_name}.password").get_str_or_default("")

    cmd = [
        "docker",
        "exec",
        container_name,
        "mysqladmin",
        "ping",
        "-h",
        "localhost",
        f"-u{user}",
        "--silent",
    ]
    if password:
        cmd.append(f"-p{password}")

    result = subprocess.run(cmd, capture_output=True)

    return BooleanResponse(kernel=context.kernel, content=result.returncode == 0)
