from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Configure clickhouse service in app config",
    tags=[
        DomainTag.DB,
        DomainTag.DB_CLICKHOUSE,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def clickhouse__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.string import string_random_token

    svc_name = service.name
    app_name = service.app_workdir.get_config().search("global.name").get_str()
    config_file = service.app_workdir.get_config_file()
    config = config_file.read_config()
    prefix = f"service.{svc_name}."

    password = (
        config.search(f"{prefix}password").get_str_or_none()
        or string_random_token()
    )

    config.set_by_path(f"{prefix}host", f"{app_name}_{svc_name}")
    config.set_by_path(f"{prefix}name", app_name)
    config.set_by_path(f"{prefix}password", password)
    config.set_by_path(f"{prefix}port_http", 8123)
    config.set_by_path(f"{prefix}port_native", 9000)
    config.set_by_path(f"{prefix}user", "default")

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured clickhouse service for app '{app_name}'")
