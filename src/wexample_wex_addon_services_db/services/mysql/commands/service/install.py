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
    description="Configure mysql service in app config",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mysql__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.string import string_random_token

    app_name = service.app_workdir.get_config().search("global.name").get_str()
    service_name = service.name
    config_file = service.app_workdir.get_config_file()
    config = config_file.read_config()

    service_prefix = f"service.{service_name}"
    config.set_by_path(f"{service_prefix}.host", f"{app_name}_{service_name}")
    config.set_by_path(f"{service_prefix}.name", app_name)
    config.set_by_path(f"{service_prefix}.password", string_random_token())
    config.set_by_path(f"{service_prefix}.port", 3306)
    config.set_by_path(f"{service_prefix}.user", "root")

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured mysql service for app '{app_name}'")
