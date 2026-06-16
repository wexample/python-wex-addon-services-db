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
    short_name="f",
    type=str,
    required=True,
    description="Dump directory name",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Dump the mongo database to a directory",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MONGO,
        EffectTag.READ_ONLY,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mongo__db__dump(
    context: ExecutionContext,
    service: AppService,
    file_name: str,
) -> str:
    import subprocess

    from wexample_app.const.globals import WORKDIR_SETUP_DIR

    app_workdir = service.app_workdir
    service_name = service.name
    runtime = app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service_name}"

    dumps_dir = (
        app_workdir.get_path() / WORKDIR_SETUP_DIR / service_name / "dumps"
    )
    dumps_dir.mkdir(parents=True, exist_ok=True)

    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "sh",
            "-lc",
            f'mongodump --out "/var/www/dumps/{file_name}" && chmod 777 -R "/var/www/dumps/{file_name}"',
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"mongodump failed:\n{result.stderr}")

    return str(dumps_dir / file_name)
