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
    description="Database name (unused, reserved for future multi-db support)",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="List available mongo dump directories and archives",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MONGO,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mongo__db__dumps_list(
    context: ExecutionContext,
    service: AppService,
    database: str | None = None,
) -> list[str]:
    from wexample_app.const.globals import WORKDIR_SETUP_DIR

    dumps_dir = (
        service.app_workdir.get_path() / WORKDIR_SETUP_DIR / service.name / "dumps"
    )
    if not dumps_dir.exists():
        return []

    results: list[str] = []
    for path in sorted(dumps_dir.iterdir()):
        if path.is_dir() or path.suffix == ".zip":
            results.append(str(path))

    return results
