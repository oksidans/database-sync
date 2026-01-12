class DbSyncError(Exception):
    """Base exception for db_sync tool"""

class ConfigError(DbSyncError):
    pass

class TunelError(DbSyncError):
    pass

class DbConnectionError(DbSyncError):
    pass
