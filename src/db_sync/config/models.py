from dataclasses import dataclass


@dataclass(frozen=True)
class DbConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    connect_timeout: int = 5


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int


@dataclass(frozen=True)
class TunnelConfig:
    ssh_host: str
    ssh_port: int
    ssh_user: str
    ssh_key_path: str | None
    local_bind_port: int
    remote_mysql_host: str
    remote_mysql_port: int


@dataclass(frozen=True)
class Settings:
    local_db: DbConfig
    remote_db: DbConfig  
    remote_endpoint: Endpoint  # used only in --direct mode
    tunnel: TunnelConfig
