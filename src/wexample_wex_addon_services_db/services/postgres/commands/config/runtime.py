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
    description="Write postgres runtime configuration",
    tags=[
        DomainTag.CONFIG,
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def postgres__config__runtime(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_config.config_value.nested_config_value import NestedConfigValue
    from wexample_helpers.helpers.dict import dict_merge

    app_workdir = service.app_workdir
    service_name = service.name

    config = app_workdir.get_config()
    db_name = config.search(f"service.{service_name}.name").get_str_or_default(
        service_name
    )

    base = app_workdir.build_runtime_config_value().to_dict()
    merged = dict_merge(base, {"db": {"main": db_name}})
    app_workdir.get_runtime_config_file().write_config(
        NestedConfigValue(raw=merged)
    )

    context.io.log(f"postgres config/runtime: written (db.main={db_name})")
