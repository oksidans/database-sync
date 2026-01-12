import MySQLdb
from dataclasses import dataclass


@dataclass(frozen=True)
class DbPingResult:
    ok: bool
    server_version: str | None = None
    error: str | None = None


class MySqlClient:
    def __init__(
        self,
        *,
        host: str,
        port: int,
        user: str,
        password: str,
        database: str,
        connect_timeout: int = 5,
    ):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connect_timeout = connect_timeout

    def ping(self) -> DbPingResult:
        try:
            conn = MySQLdb.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                passwd=self.password,
                db=self.database,
                connect_timeout=self.connect_timeout,  
                charset="utf8mb4",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT VERSION()")
                ver = cur.fetchone()[0]
                cur.close()
                return DbPingResult(ok=True, server_version=str(ver))
            finally:
                conn.close()
        except Exception as e:
            return DbPingResult(ok=False, error=str(e))
