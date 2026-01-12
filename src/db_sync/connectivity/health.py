from dataclasses import dataclass

from db_sync.config.settings import Settings
from db_sync.connectivity.db import MySqlClient
from db_sync.connectivity.ssh_tunnel import SshTunnel


@dataclass
class ConnectivityReport:
    local_db_ok: bool
    local_db_info: str
    tunnel_ok: bool
    tunnel_info: str
    remote_db_ok: bool
    remote_db_info: str


def run_connectivity_check(settings: Settings, *, direct: bool = False) -> ConnectivityReport:
    """
    - Always ping local DB
    - If direct=False: establish SSH tunnel and ping remote DB through tunnel
    - If direct=True: skip tunnel and ping remote DB directly
    """

    # --- Local DB check ---
    local_client = MySqlClient(
        host=settings.local_db.host,
        port=settings.local_db.port,
        user=settings.local_db.user,
        password=settings.local_db.password,
        database=settings.local_db.database,
        connect_timeout=settings.local_db.connect_timeout,
    )
    local_ping = local_client.ping()

    tunnel_ok = False
    tunnel_info = "SKIPPED (direct mode)" if direct else "FAILED"
    remote_ok = False
    remote_info = "FAILED"

    try:
        if direct:
            # --- Remote DB direct ---
            remote_client = MySqlClient(
                host=settings.remote_endpoint.host,
                port=settings.remote_endpoint.port,
                user=settings.remote_db.user,
                password=settings.remote_db.password,
                database=settings.remote_db.database,
                connect_timeout=settings.remote_db.connect_timeout,
            )
            remote_ping = remote_client.ping()
            remote_ok = bool(remote_ping.ok)
            remote_info = (
                remote_ping.server_version
                if remote_ping.ok
                else (remote_ping.error or "unknown error")
            )

        else:
            # --- SSH Tunnel + Remote DB (via tunnel) ---
            tunnel = SshTunnel(
                ssh_host=settings.tunnel.ssh_host,
                ssh_port=settings.tunnel.ssh_port,
                ssh_user=settings.tunnel.ssh_user,
                ssh_key_path=settings.tunnel.ssh_key_path,
                local_port=settings.tunnel.local_bind_port,
                remote_mysql_host=settings.tunnel.remote_mysql_host,
                remote_mysql_port=settings.tunnel.remote_mysql_port,
            )

            with tunnel:
                tunnel_ok = True
                tunnel_info = f"Tunnel up on 127.0.0.1:{settings.tunnel.local_bind_port}"

                remote_client = MySqlClient(
                    host="127.0.0.1",
                    port=settings.tunnel.local_bind_port,
                    user=settings.remote_db.user,
                    password=settings.remote_db.password,
                    database=settings.remote_db.database,
                    connect_timeout=settings.remote_db.connect_timeout,
                )
                remote_ping = remote_client.ping()
                remote_ok = bool(remote_ping.ok)
                remote_info = (
                    remote_ping.server_version
                    if remote_ping.ok
                    else (remote_ping.error or "unknown error")
                )

    except Exception as e:
        # If tunnel was attempted and failed before coming up
        if not direct and not tunnel_ok:
            tunnel_info = str(e)
        else:
            remote_info = str(e)

    return ConnectivityReport(
        local_db_ok=bool(local_ping.ok),
        local_db_info=local_ping.server_version if local_ping.ok else (local_ping.error or "unknown error"),
        tunnel_ok=tunnel_ok if not direct else True,  # in direct mode, treat tunnel as OK (skipped)
        tunnel_info=tunnel_info,
        remote_db_ok=remote_ok,
        remote_db_info=remote_info,
    )
