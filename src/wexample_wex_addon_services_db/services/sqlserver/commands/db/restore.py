from __future__ import annotations

import subprocess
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
    name="file_name",
    short_name="f",
    type=str,
    required=True,
    description="Backup file name (must exist in /var/opt/mssql/dumps/)",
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
    description="Restore a SQL Server database from a .bak dump",
    tags=[
        DomainTag.DB,
        DomainTag.DB_SQLSERVER,
        EffectTag.DESTRUCTIVE,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.DANGEROUS,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def sqlserver__db__restore(
    context: ExecutionContext,
    service: AppService,
    file_name: str,
    database: str | None = None,
) -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    svc_name = service.name
    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{svc_name}"
    db_name = (
        database
        or runtime.search("db.main").get_str_or_none()
        or runtime.search("app.name").get_str()
    )
    svc_prefix = f"service.{svc_name}"
    user = runtime.search(f"{svc_prefix}.user").get_str_or_default("sa")
    password = runtime.search(f"{svc_prefix}.password").get_str_or_default("")

    query = (
        f"USE master; ALTER DATABASE [{db_name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
        f"RESTORE DATABASE [{db_name}] FROM DISK = '/var/opt/mssql/dumps/{file_name}' WITH REPLACE; "
        f"ALTER DATABASE [{db_name}] SET MULTI_USER;"
    )
    result = subprocess.run(
        build_sqlcmd_command(
            container_name=container_name,
            user=user,
            password=password,
            database="master",
            query=query,
        ),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"sqlserver db/restore failed:\n{result.stderr}")
