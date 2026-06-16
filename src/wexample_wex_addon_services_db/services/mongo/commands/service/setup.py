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
    description="Initialize mongo service filesystem requirements",
    tags=[
        DomainTag.DB,
        DomainTag.DB_MONGO,
        DomainTag.SERVICE,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def mongo__service__setup(
    context: ExecutionContext,
    service: AppService,
) -> None:
    import subprocess

    keyfile_path = service.app_workdir.get_path() / "mongo-keyfile"
    try:
        if keyfile_path.stat().st_size > 0:
            return
    except OSError:
        pass
    key = subprocess.check_output(["openssl", "rand", "-base64", "756"])
    keyfile_path.write_bytes(key.replace(b"\n", b""))
    context.io.log("Generated mongo-keyfile")
