from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_app.const.globals import (
            WORKDIR_LOCAL_DIR_NAME,
            WORKDIR_SETUP_DIR,
        )
        from wexample_filestate.const.disk import DiskItemType

        return {
            "children": [
                {
                    "name": WORKDIR_SETUP_DIR,
                    "type": DiskItemType.DIRECTORY,
                    "children": [
                        {
                            "name": WORKDIR_LOCAL_DIR_NAME,
                            "type": DiskItemType.DIRECTORY,
                            "children": [
                                {
                                    "name": "mysql.cnf",
                                    "type": DiskItemType.FILE,
                                    "should_exist": True,
                                    "mode": {
                                        "permissions": "600",
                                    },
                                },
                            ],
                        },
                    ],
                },
            ]
        }
