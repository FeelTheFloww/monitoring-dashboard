"""Tests for ssh_deploy module."""
import pytest
from unittest.mock import MagicMock, patch, PropertyMock

from ssh_deploy import DeployConfig, DeployError, deploy, DOCKER_IMAGE


# ---------------------------------------------------------------------------
# DeployConfig
# ---------------------------------------------------------------------------

def test_deploy_config_defaults():
    cfg = DeployConfig(
        hostname="10.0.0.1",
        ssh_port=22,
        username="root",
        password="secret",
        nickname="My Server",
    )
    assert cfg.agent_port == 8080
    assert cfg.log_path == "/var/log/apache2/other_vhosts_access.log"


def test_deploy_config_custom():
    cfg = DeployConfig(
        hostname="10.0.0.2",
        ssh_port=2222,
        username="admin",
        password="pass",
        nickname="Custom",
        agent_port=9090,
        log_path="/tmp/access.log",
    )
    assert cfg.ssh_port == 2222
    assert cfg.agent_port == 9090
    assert cfg.log_path == "/tmp/access.log"


# ---------------------------------------------------------------------------
# DeployError
# ---------------------------------------------------------------------------

def test_deploy_error_is_exception():
    err = DeployError("oops")
    assert isinstance(err, Exception)
    assert str(err) == "oops"


# ---------------------------------------------------------------------------
# DOCKER_IMAGE constant
# ---------------------------------------------------------------------------

def test_docker_image_constant():
    assert "monitoring_server" in DOCKER_IMAGE


# ---------------------------------------------------------------------------
# deploy() — paramiko not installed
# ---------------------------------------------------------------------------

def test_deploy_raises_when_paramiko_missing():
    cfg = DeployConfig("h", 22, "u", "p", "n")
    with patch.dict("sys.modules", {"paramiko": None}):
        with pytest.raises(DeployError, match="paramiko not installed"):
            deploy(cfg)


# ---------------------------------------------------------------------------
# deploy() — SSH connection failure
# ---------------------------------------------------------------------------

def test_deploy_raises_on_ssh_failure():
    cfg = DeployConfig("bad-host", 22, "u", "p", "n")
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    mock_client.connect.side_effect = Exception("Connection refused")

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with pytest.raises(DeployError, match="SSH connection failed"):
            deploy(cfg)


# ---------------------------------------------------------------------------
# deploy() — Docker not installed
# ---------------------------------------------------------------------------

def _make_run_side_effect(responses):
    """Map exec_command calls to (stdout, stderr) pairs."""
    call_iter = iter(responses)

    def exec_command(cmd, timeout=30):
        out_txt, err_txt = next(call_iter)
        stdout = MagicMock()
        stdout.read.return_value = out_txt.encode()
        stderr = MagicMock()
        stderr.read.return_value = err_txt.encode()
        return MagicMock(), stdout, stderr

    return exec_command


def test_deploy_raises_when_docker_missing():
    cfg = DeployConfig("host", 22, "u", "p", "nick")
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    # docker --version → no "Docker" in output
    mock_client.exec_command.side_effect = _make_run_side_effect([
        ("no docker here", ""),
    ])

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with pytest.raises(DeployError, match="Docker is not installed"):
            deploy(cfg)

    mock_client.close.assert_called_once()


def test_deploy_raises_when_docker_pull_fails():
    cfg = DeployConfig("host", 22, "u", "p", "nick")
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    mock_client.exec_command.side_effect = _make_run_side_effect([
        ("Docker version 24.0", ""),   # docker --version OK
        ("", "Error: pull access denied"),  # docker pull fails
    ])

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with pytest.raises(DeployError, match="docker pull failed"):
            deploy(cfg)

    mock_client.close.assert_called_once()


def test_deploy_raises_when_docker_run_fails():
    cfg = DeployConfig("host", 22, "u", "p", "nick")
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    mock_client.exec_command.side_effect = _make_run_side_effect([
        ("Docker version 24.0", ""),   # docker --version
        ("sha256:abc", ""),             # docker pull OK
        ("", ""),                       # docker rm
        ("", "Error: port in use"),     # docker run fails
    ])

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with pytest.raises(DeployError, match="docker run failed"):
            deploy(cfg)

    mock_client.close.assert_called_once()


def test_deploy_raises_when_health_check_fails():
    cfg = DeployConfig("host", 22, "u", "p", "nick", agent_port=8080)
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    mock_client.exec_command.side_effect = _make_run_side_effect([
        ("Docker version 24.0", ""),   # docker --version
        ("sha256:abc", ""),             # docker pull
        ("", ""),                       # docker rm
        ("container_id_abc", ""),       # docker run OK
        ("503", ""),                    # health check fails
    ])

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with patch("time.sleep"):
            with pytest.raises(DeployError, match="health check failed"):
                deploy(cfg)

    mock_client.close.assert_called_once()


def test_deploy_success():
    cfg = DeployConfig("myhost", 22, "u", "p", "nick", agent_port=8080)
    mock_paramiko = MagicMock()
    mock_client = MagicMock()
    mock_paramiko.SSHClient.return_value = mock_client
    mock_paramiko.AutoAddPolicy.return_value = MagicMock()
    mock_client.exec_command.side_effect = _make_run_side_effect([
        ("Docker version 24.0", ""),   # docker --version
        ("sha256:abc", ""),             # docker pull
        ("", ""),                       # docker rm
        ("container_id_abc", ""),       # docker run
        ("200", ""),                    # health check OK
    ])

    with patch.dict("sys.modules", {"paramiko": mock_paramiko}):
        with patch("time.sleep"):
            result = deploy(cfg)

    assert result == "http://myhost:8080"
    mock_client.close.assert_called_once()
