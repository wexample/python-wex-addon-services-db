from __future__ import annotations

import shlex

# Pre-joined at import time — avoids rebuilding and re-joining the identical
# four-line shell header on every call to build_sqlcmd_command.
_SQLCMD_SCRIPT_PREFIX: str = "; ".join((
    'SQLCMD_BIN="/opt/mssql-tools18/bin/sqlcmd"',
    'if [ ! -x "$SQLCMD_BIN" ]; then SQLCMD_BIN="/opt/mssql-tools/bin/sqlcmd"; fi',
    'if [ ! -x "$SQLCMD_BIN" ]; then SQLCMD_BIN="$(command -v sqlcmd)"; fi',
    '[ -n "$SQLCMD_BIN" ] || { echo "sqlcmd not found" >&2; exit 127; }',
))


def build_sqlcmd_command(
    *,
    container_name: str,
    user: str,
    password: str,
    database: str | None = None,
    query: str | None = None,
    interactive: bool = False,
) -> list[str]:
    command_parts = [
        'exec "$SQLCMD_BIN"',
        "-S localhost",
        f"-U {shlex.quote(user)}",
    ]

    if database:
        command_parts.append(f"-d {shlex.quote(database)}")

    if interactive:
        command_parts.append("-C")
    else:
        command_parts.append("-C -h -1 -W")
        if query is not None:
            command_parts.append(f"-Q {shlex.quote(f'SET NOCOUNT ON; {query}')}")

    inline_script = _SQLCMD_SCRIPT_PREFIX + "; " + " ".join(command_parts)

    command = ["docker", "exec", "-e", f"SQLCMDPASSWORD={password}"]
    if interactive:
        command.append("-ti")
    command.extend([container_name, "sh", "-lc", inline_script])
    return command
