import socket
import subprocess
import time
from dataclasses import dataclass

from db_sync.core.exceptions import TunelError

def _wait_for_port(host: str, port: int, timeout_s: int=5) -> None:
    """This function ensures the connectivity timeout handle with grase"""
    deadline = time.time() + timeout_s
    last_err = None
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return
        except OSError as e:
            last_err = e
            time.sleep(0.2)
    raise TunelError(f"Tunnel port not available on {host}:{port}. Last error was {last_err}")            

@dataclass(frozen=True)
class TunnelHandle:
    process: subprocess.Popen
    local_port: int

class SshTunnel:
    """
    SSH local port-forward tunnel:
      Used to create a secure tunel between local and remote host
      localhost:<local_port> -> <remote_mysql_host>:<remote_mysql_port> on <ssh_host>
    """    
    def __init__(
            self,
            *,
            ssh_host: str,
            ssh_port: int,
            ssh_user: str,
            ssh_key_path: str,
            local_port: int,
            remote_mysql_host: str,
            remote_mysql_port: int,
    ):
        self.ssh_host = ssh_host
        self.ssh_port = ssh_port
        self.ssh_user = ssh_user
        self.ssh_key_path = ssh_key_path
        self.local_port = local_port
        self.remote_mysql_port = remote_mysql_port
        self.remote_mysql_host = remote_mysql_host
        self._handle: TunnelHandle | None=None
    

    def start(self)->TunnelHandle:
        """Cgeck if the TunelHandle object is not NOne to start the conn"""
        if self._handle is not None:
            return self._handle
        #registrujem opcije komande
        cmd = [
            "ssh", 
            "-i" ,self.ssh_key_path,
            "-p", str(self.ssh_port),
            "-N",
            "-L", f"{self.local_port}:{self.remote_mysql_host}:{self.remote_mysql_port}",
            "-o", "ExitOnForwardFailure=yes",
            "-o", "ServerAliveInterval=15",
            "-o", "ServerAliveCountMax=3",
            f"{self.ssh_user}@{self.ssh_host}",
        ]
        #Trying to run background process to establish a ssl tunel
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        except FileNotFoundError:
            raise TunelError("ssh binary not found. Install OpenSSH client on this machine.")
        
        time.sleep(0.4)

        if proc.poll() is not None:
            out, err = proc.communicate(timeout=2)
            raise TunelError(f"SSH tunnel failed to start.\nSTDOUT: {out}\nSTDERR: {err}")
        
        #Check if the Tunel is alive and holding
        _wait_for_port("127.0.0.1", self.local_port, timeout_s=5)

        self._handle = TunnelHandle(process=proc, local_port=self.local_port)

        return self._handle


    def stop(self)->None:
        """Ensure that SSH Tunel is actually closed"""
        if self._handle is None:
            return
        proc = self._handle.process
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()    

    def __enter__(self)->TunnelHandle:
        return self.start()

    def __exit__(self, exc_type, exc, tb)->None:
        self.stop



