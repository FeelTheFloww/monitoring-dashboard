"""SSH deployment helper — installs the monitoring agent on a remote server."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)

DOCKER_IMAGE = "parzyval54/monitoring_server:latest"


@dataclass
class DeployConfig:
    hostname: str
    ssh_port: int
    username: str
    password: str
    nickname: str
    agent_port: int = 8080
    log_path: str = "/var/log/apache2/other_vhosts_access.log"


class DeployError(Exception):
    pass


def deploy(cfg: DeployConfig) -> str:
    """
    SSH into a server and deploy the monitoring agent container.

    Returns the agent URL on success (e.g. http://host:8080).
    Raises DeployError with a human-readable message on failure.
    """
    try:
        import paramiko
    except ImportError:
        raise DeployError("paramiko not installed — run: pip install paramiko")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        client.connect(
            cfg.hostname,
            port=cfg.ssh_port,
            username=cfg.username,
            password=cfg.password,
            timeout=10,
        )
    except Exception as e:
        raise DeployError(f"SSH connection failed: {e}")

    def run(cmd: str, timeout: int = 30) -> tuple[str, str]:
        _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
        return stdout.read().decode().strip(), stderr.read().decode().strip()

    try:
        # 1. Check Docker is installed
        out, err = run("docker --version")
        if "Docker" not in out:
            raise DeployError("Docker is not installed on this server.")

        # 2. Pull latest image
        _, err = run(f"docker pull {DOCKER_IMAGE}", timeout=60)
        if err and "Error" in err:
            raise DeployError(f"docker pull failed: {err}")

        # 3. Remove existing container if any
        run(f"docker rm -f monitoring-server 2>/dev/null || true")

        # 4. Run the container with all required flags
        run_cmd = (
            f"docker run -d --name monitoring-server --restart unless-stopped "
            f"--pid=host "
            f"-p {cfg.agent_port}:{cfg.agent_port} "
            f"-e AGENT_NICKNAME={cfg.nickname} "
            f"-e AGENT_APP_PORT={cfg.agent_port} "
            f"-e APACHE_LOG_PATH={cfg.log_path} "
            f"-v /var/log/apache2:/var/log/apache2:ro "
            f"{DOCKER_IMAGE}"
        )
        out, err = run(run_cmd)
        if err and "Error" in err:
            raise DeployError(f"docker run failed: {err}")

        # 5. Wait for startup
        time.sleep(6)

        # 6. Verify health
        out, _ = run(f"curl -s -o /dev/null -w '%{{http_code}}' http://localhost:{cfg.agent_port}/health")
        if out != "200":
            raise DeployError(f"Agent started but health check failed (got: {out})")

    finally:
        client.close()

    return f"http://{cfg.hostname}:{cfg.agent_port}"
