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
    name="database",
    short_name="d",
    type=str,
    required=False,
    description="Database name (defaults to db.main from runtime config)",
)
@option(
    name="recreate",
    short_name="r",
    type=bool,
    required=False,
    default=True,
    description="Recreate an empty database after drop",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Drop and optionally recreate the postgres database",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        EffectTag.DESTRUCTIVE,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.DANGEROUS,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def postgres__db__destroy(
    context: ExecutionContext,
    service: AppService,
    database: str | None = None,
    recreate: bool = True,
) -> None:
    import subprocess

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    svc_name = service.name
    container_name = f"{app_project_name}_{svc_name}"
    db_name = (
        database
        or runtime.search(f"service.{svc_name}.name").get_str_or_none()
        or runtime.search("db.main").get_str_or_none()
        or runtime.search("app.name").get_str()
    )
    # Use `template1` (always present, never the active app db) when the
    # target db itself is named `postgres` — otherwise psql would connect to
    # the very db we're about to drop and postgres refuses with "cannot drop
    # the currently open database".
    fallback_database = "template1" if db_name == "postgres" else "postgres"
    user = runtime.search(f"service.{svc_name}.user").get_str_or_default("postgres")
    password = runtime.search(f"service.{svc_name}.password").get_str_or_default("")

    # Hoist the constant docker-exec prefix out of the closure so each
    # run_psql call only appends [sql] instead of rebuilding the full list.
    _cmd_prefix = [
        "docker", "exec",
        "-e", f"PGPASSWORD={password}",
        container_name,
        "psql",
        "-h", "localhost",
        "-U", user,
        "-d", fallback_database,
        "-c",
    ]

    def run_psql(sql: str, message: str) -> None:
        context.io.log(message)
        result = subprocess.run(
            _cmd_prefix + [sql],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"postgres db/destroy failed:\n{result.stderr}")

    run_psql(
        (
            "SELECT pg_terminate_backend(pg_stat_activity.pid) "
            f"FROM pg_stat_activity WHERE pg_stat_activity.datname = '{db_name}' "
            "AND pid <> pg_backend_pid();"
        ),
        f'Terminating connections to the database "{db_name}"',
    )
    run_psql(
        f'DROP DATABASE IF EXISTS "{db_name}";', f'Dropping the database "{db_name}"'
    )

    if recreate:
        run_psql(
            f'CREATE DATABASE "{db_name}";', f'Creating an empty database "{db_name}"'
        )
