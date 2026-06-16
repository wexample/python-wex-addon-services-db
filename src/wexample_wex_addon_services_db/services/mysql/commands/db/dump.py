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
    name="file_name",
    type=str,
    required=True,
    description="Dump file name (without extension)",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Dump the mysql database to a .sql file",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MYSQL,
        EffectTag.READ_ONLY,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mysql__db__dump(
    context: ExecutionContext,
    service: AppService,
    file_name: str,
) -> str:
    import subprocess

    from wexample_app.const.globals import WORKDIR_SETUP_DIR

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    db_name = (
        runtime.search("db.main").get_str_or_none()
        or runtime.search("app.name").get_str()
    )

    sql_file = f"{file_name}.sql"
    dumps_dir = (
        service.app_workdir.get_path() / WORKDIR_SETUP_DIR / service.name / "dumps"
    )
    dumps_dir.mkdir(parents=True, exist_ok=True)

    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "bash",
            "-c",
            f"mysqldump --defaults-extra-file=/tmp/mysql.cnf {db_name} > /var/www/dumps/{sql_file}",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"mysqldump failed:\n{result.stderr}")

    return str(dumps_dir / sql_file)
