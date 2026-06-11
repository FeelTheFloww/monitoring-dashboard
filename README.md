# monitoring-dashboard

**English** | [Français](README.fr.md)

![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white) ![Plotly Dash](https://img.shields.io/badge/Plotly_Dash-3F4F75?logo=plotly&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white) ![GitLab CI](https://img.shields.io/badge/GitLab_CI-FC6D26?logo=gitlab&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)

> 🎓 Team project — DevOps course, Télécom Saint-Étienne (IMT Mines-Télécom). Mirrored from the school's GitLab.

A real-time web dashboard that displays the health of multiple servers monitored by the [monitoring-server](https://github.com/FeelTheFloww/monitoring-server) agent.

It polls each agent's HTTP API in parallel and renders charts, gauges and tables so an operator can assess a whole server fleet at a glance.

## Features

- **Overview**: multi-server grid summarizing name, hostname, IP, health status and average CPU/RAM usage.
- **Per-server views**: system health (CPU/RAM/disk gauges, processor specs, history charts), disk usage, network traffic, active processes and WordPress log statistics.
- **Alerts & error handling**: cross-cutting alerts and connection errors — an unreachable server never crashes the dashboard.
- **Settings**: add/remove servers dynamically (by URL) and customize the refresh rate.
- **Auto-refresh**: polls every server in parallel at a configurable interval.

## Requirements

- Python ≥ 3.13
- The [monitoring-server](https://github.com/FeelTheFloww/monitoring-server) agent running on each server to monitor.

## Installation

```sh
git clone https://github.com/FeelTheFloww/monitoring-dashboard.git
cd monitoring-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# dev dependencies (tests, lint, coverage):
make environment
```

## Usage

```sh
make run        # or: python3 app.py
```

Then open http://localhost:8050. To connect servers, go to **Settings** and add each agent by its base URL, e.g. `http://my-server.example.com:8000`.

## Docker

```sh
docker build -t monitoring_dashboard .
docker run -p 8050:8050 monitoring_dashboard
```

## Development

```sh
make ruff       # lint & autofix with ruff
make test       # run unit tests
make coverage   # tests + coverage report
make help       # list all commands
```

## CI

The GitLab CI pipeline (`.gitlab-ci.yml`) runs: CI image build → `ruff` lint → unit tests → coverage → app image build & registry push (main branch only).

## Troubleshooting agent connections

If a server shows as failing, check the agent is reachable from the dashboard machine:

```sh
nc -vz <hostname> 8080
curl http://<hostname>:8080/health
```

Port reference: `8050` dashboard, `8080` expected public agent port, `8000` agent's internal container port.

---

## 🗺️ Possible improvements

- [ ] User authentication and roles
- [ ] Persistent history database (now in-memory)
- [ ] CSV/PDF export of metrics
- [ ] Dark mode and customizable layouts
