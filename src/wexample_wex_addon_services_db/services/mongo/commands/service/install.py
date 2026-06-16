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
    description="Configure mongo service in app config",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MONGO,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mongo__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    app_workdir = service.app_workdir
    service_name = service.name
    app_name = app_workdir.get_config().search("global.name").get_str()
    config_file = app_workdir.get_config_file()
    config = config_file.read_config()

    service_prefix = f"service.{service_name}"
    config.set_by_path(f"{service_prefix}.host", f"{app_name}_{service_name}")
    config.set_by_path(f"{service_prefix}.name", app_name)
    config.set_by_path(f"{service_prefix}.port", 27017)

    config_file.write_config(config)
    app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured mongo service for app '{app_name}'")
