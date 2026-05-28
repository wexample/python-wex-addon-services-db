from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_app.const.globals import WORKDIR_SETUP_DIR
        from wexample_filestate.const.disk import DiskItemType

        # clickhouse container runs as uid 101 / gid 101 (user `clickhouse` in
        # the official alpine image). Data and logs live under .wex/ to match
        # the pattern used by postgres/mysql (APP_SETUP_PATH mounts).
        return {
            "children": [
                {
                    "name": WORKDIR_SETUP_DIR,
                    "type": DiskItemType.DIRECTORY,
                    "children": [
                        {
                            "name": "clickhouse",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                            "mode": {
                                "owner": "101:101",
                                "permissions": "750",
                                "recursive": True,
                            },
                            "children": [
                                {
                                    "name": "data",
                                    "type": DiskItemType.DIRECTORY,
                                    "should_exist": True,
                                },
                                {
                                    "name": "logs",
                                    "type": DiskItemType.DIRECTORY,
                                    "should_exist": True,
                                },
                            ],
                        }
                    ],
                }
            ]
        }
