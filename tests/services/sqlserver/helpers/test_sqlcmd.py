from __future__ import annotations


def test_build_sqlcmd_command_non_interactive_basics() -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    cmd = build_sqlcmd_command(
        container_name="db", user="sa", password="secret"
    )

    assert cmd[:4] == ["docker", "exec", "-e", "SQLCMDPASSWORD=secret"]
    assert "-ti" not in cmd
    assert cmd[-4] == "db"
    assert cmd[-3:-1] == ["sh", "-lc"]

    script = cmd[-1]
    assert "-S localhost" in script
    assert "-U sa" in script
    assert "-C -h -1 -W" in script


def test_build_sqlcmd_command_adds_database_flag() -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    cmd = build_sqlcmd_command(
        container_name="db", user="sa", password="p", database="mydb"
    )

    assert "-d mydb" in cmd[-1]


def test_build_sqlcmd_command_adds_query_with_nocount() -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    cmd = build_sqlcmd_command(
        container_name="db", user="sa", password="p", query="SELECT 1"
    )

    assert "SET NOCOUNT ON; SELECT 1" in cmd[-1]
    assert "-Q" in cmd[-1]


def test_build_sqlcmd_command_interactive_adds_ti_and_omits_query_flags() -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    cmd = build_sqlcmd_command(
        container_name="db", user="sa", password="p", interactive=True
    )

    assert "-ti" in cmd
    script = cmd[-1]
    assert "-h -1 -W" not in script


def test_build_sqlcmd_command_quotes_user_with_spaces() -> None:
    from wexample_wex_addon_services_db.services.sqlserver.helpers.sqlcmd import (
        build_sqlcmd_command,
    )

    cmd = build_sqlcmd_command(
        container_name="db", user="my user", password="p"
    )

    assert "'my user'" in cmd[-1]
