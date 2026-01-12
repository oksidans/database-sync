from db_sync.config.settings import load_settings
from db_sync.connectivity.health import run_connectivity_check


def run(env_path: str = ".env", direct: bool = False) -> int:
    settings = load_settings(env_path)
    rep = run_connectivity_check(settings, direct=direct)

    print("\n=== Connectivity Report ===")
    print(f"Local DB : {'OK' if rep.local_db_ok else 'FAIL'} | {rep.local_db_info}")
    print(f"Tunnel   : {'OK' if rep.tunnel_ok else 'FAIL'} | {rep.tunnel_info}")
    print(f"Remote DB: {'OK' if rep.remote_db_ok else 'FAIL'} | {rep.remote_db_info}")
    print("===========================\n")

    return 0 if (rep.local_db_ok and rep.remote_db_ok and (rep.tunnel_ok or direct)) else 1
