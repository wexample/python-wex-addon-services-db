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
    description="Configure postgres service in app config",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def postgres__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.string import string_random_token

    app_workdir = service.app_workdir
    svc_name = service.name
    prefix = f"service.{svc_name}."

    app_name = app_workdir.get_config().search("global.name").get_str()
    config_file = app_workdir.get_config_file()
    config = config_file.read_config()

    config.set_by_path(f"{prefix}host", f"{app_name}_{svc_name}")
    config.set_by_path(f"{prefix}name", app_name)
    config.set_by_path(f"{prefix}password", string_random_token())
    config.set_by_path(f"{prefix}port", 5432)
    config.set_by_path(f"{prefix}user", "postgres")

    config_file.write_config(config)
    app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured postgres service for app '{app_name}'")
