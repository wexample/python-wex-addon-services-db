from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService

# Neo4j container runs as uid 7474 (neo4j user) — hoisted to avoid per-call allocation
_NEO4J_MODE: dict = {"owner": "7474:7474", "permissions": "755", "recursive": True}
_NEO4J_DIRS: tuple = ("logs", "data", "plugins")


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_filestate.const.disk import DiskItemType

        return {
            "children": [
                {"name": name, "type": DiskItemType.DIRECTORY, "should_exist": True, "mode": _NEO4J_MODE}
                for name in _NEO4J_DIRS
            ]
        }
