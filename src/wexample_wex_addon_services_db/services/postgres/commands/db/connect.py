from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.option import option
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@option(
    name="protocol",
    short_name="p",
    type=str,
    required=False,
    default="postgresql",
    description="Connection protocol",
)
@option(
    name="database",
    short_name="d",
    type=str,
    required=False,
    description="Database name",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Return postgres connection string",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def postgres__db__connect(
    context: ExecutionContext,
    service: AppService,
    protocol: str = "postgresql",
    database: str | None = None,
) -> str:
    runtime = service.app_workdir.get_runtime_config()
    svc_prefix = f"service.{service.name}"
    user = runtime.search(f"{svc_prefix}.user").get_str_or_default("postgres")
    password = runtime.search(f"{svc_prefix}.password").get_str_or_default("")
    db_name = (
        database
        or runtime.search(f"{svc_prefix}.name").get_str_or_none()
        or runtime.search("db.main").get_str_or_default(service.name)
    )

    return f'{protocol}://{user}:"{password}"@localhost/{db_name}'
