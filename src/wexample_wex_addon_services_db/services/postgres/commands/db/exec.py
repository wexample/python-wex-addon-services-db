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
    name="sql",
    short_name="c",
    type=str,
    required=True,
    description="SQL command to execute",
)
@option(
    name="database",
    short_name="d",
    type=str,
    required=False,
    description="Database name (defaults to db.main from runtime config)",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Execute a SQL command in postgres",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def postgres__db__exec(
    context: ExecutionContext,
    service: AppService,
    sql: str,
    database: str | None = None,
) -> AbstractResponse:
    from wexample_app.response.shell_command_response import ShellCommandResponse

    runtime = service.app_workdir.get_runtime_config()
    svc_name = service.name
    svc_prefix = f"service.{svc_name}"
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{svc_name}"
    db_name = (
        database
        or runtime.search(f"{svc_prefix}.name").get_str_or_none()
        or runtime.search("db.main").get_str_or_none()
        or runtime.search("app.name").get_str()
    )
    user = runtime.search(f"{svc_prefix}.user").get_str_or_default("postgres")
    password = runtime.search(f"{svc_prefix}.password").get_str_or_default("")

    return ShellCommandResponse(
        kernel=context.kernel,
        content=[
            "docker",
            "exec",
            "-e",
            f"PGPASSWORD={password}",
            container_name,
            "psql",
            "-h",
            "localhost",
            "-U",
            user,
            "-d",
            db_name,
            "--pset=pager=off",
            "-t",
            "-A",
            "-c",
            sql,
        ],
    )
