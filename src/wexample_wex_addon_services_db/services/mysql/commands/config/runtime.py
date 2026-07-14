from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE
from wexample_wex_core.decorator.attach import ATTACH_POSITION_AFTER, attach

from wexample_wex_addon_services_db.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService

MYSQL_CONF_FILE = "mysql.cnf"


# Runs after every app/start so .wex/local/mysql.cnf is (re)generated from
# config.yml. Without this the file is created empty by the app_service rectify
# and never filled, so mysqldump/mysql connect as root with no password (error
# 1045). Position AFTER guarantees the rectify has already created .wex/local/.
# is_attachment_active() (ServiceCommandResolver) fires it only for apps that
# actually declare the mysql service.
@attach(position=ATTACH_POSITION_AFTER, command="app::app/start")
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Write mysql runtime configuration",
    tags=[
        DomainTag.CONFIG,
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mysql__config__runtime(
    context: ExecutionContext,
    service: AppService,
) -> None:
    import os

    from wexample_config.config_value.nested_config_value import NestedConfigValue
    from wexample_helpers.helper.dict import dict_merge

    app_workdir = service.app_workdir
    service_name = service.name

    # Read service credentials from config.yml
    config = app_workdir.get_config()
    svc_prefix = f"service.{service_name}."
    user = config.search(f"{svc_prefix}user").get_str_or_default("root")
    password = config.search(f"{svc_prefix}password").get_str_or_default("")
    db_name = config.search(f"{svc_prefix}name").get_str_or_default(service_name)

    nl = os.linesep
    cnf_path = app_workdir.get_local_dir_path() / MYSQL_CONF_FILE
    cnf_path.write_text(
        f"[client]{nl}"
        f'user = "{user}"{nl}'
        f'password = "{password}"{nl}'
    )
    cnf_path.chmod(0o600)

    # Write db.main into runtime config
    base = app_workdir.build_runtime_config_value().to_dict()
    merged = dict_merge(base, {"db": {"main": db_name}})
    app_workdir.get_runtime_config_file().write_config(NestedConfigValue(raw=merged))

    context.io.log(f"mysql config/runtime: written (db.main={db_name}, cnf={cnf_path})")
