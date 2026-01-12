from decouple import AutoConfig

from db_sync.config.models import DbConfig, Endpoint, Settings, TunnelConfig


def load_settings(env_path: str = ".env") -> Settings:
    config = AutoConfig(search_path=".")

    # decouple AutoConfig ne prima direktno env_path kao argument uvek isto,
    # pa je najstabilnije da se .env nalazi u cwd ili da se kripta podigrne iz root-a projekta.


    #  Local DB 
    local_db = DbConfig(
        host=config("LOCAL_DB_HOST", default="127.0.0.1"),
        port=config("LOCAL_DB_PORT", default=3306, cast=int),
        user=config("LOCAL_DB_USER"),
        password=config("LOCAL_DB_PASSWORD"),
        database=config("LOCAL_DB_NAME"),
        connect_timeout=config("LOCAL_DB_CONNECT_TIMEOUT", default=5, cast=int),
    )

    # Remote DB creds 
    remote_db = DbConfig(
        host=config("REMOTE_DB_HOST", default="127.0.0.1"),   # not used in tunnel mode
        port=config("REMOTE_DB_PORT", default=3306, cast=int), # not used in tunnel mode
        user=config("REMOTE_DB_USER"),
        password=config("REMOTE_DB_PASSWORD"),
        database=config("REMOTE_DB_NAME"),
        connect_timeout=config("REMOTE_DB_CONNECT_TIMEOUT", default=5, cast=int),
    )

    # Direct endpoint (no tunnel)
    # If you don't set DIRECT_REMOTE_HOST/PORT, fallback to REMOTE_DB_HOST/PORT
    remote_endpoint = Endpoint(
        host=config("DIRECT_REMOTE_HOST", default=remote_db.host),
        port=config("DIRECT_REMOTE_PORT", default=remote_db.port, cast=int),
    )

    #  SSH Tunnel 
    tunnel = TunnelConfig(
        ssh_host=config("SSH_HOST"),
        ssh_port=config("SSH_PORT", default=22, cast=int),
        ssh_user=config("SSH_USER"),
        ssh_key_path=config("SSH_KEY_PATH", default=None),
        local_bind_port=config("TUNNEL_LOCAL_PORT", default=33070, cast=int),
        remote_mysql_host=config("TUNNEL_REMOTE_MYSQL_HOST", default="127.0.0.1"),
        remote_mysql_port=config("TUNNEL_REMOTE_MYSQL_PORT", default=3306, cast=int),
    )

    return Settings(
        local_db=local_db,
        remote_db=remote_db,
        remote_endpoint=remote_endpoint,
        tunnel=tunnel,
    )
