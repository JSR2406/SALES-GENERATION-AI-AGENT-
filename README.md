# Autonomous B2B Sales Agent

![React](https://img.shields.io/badge/React-18-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.111-blue) ![LangGraph](https://img.shields.io/badge/LangGraph-Production-orange)

## Historical deployment links (not verified for this revision)
- **Web Application**: [https://web-m9w0vykcw-invicis-projects.vercel.app](https://web-m9w0vykcw-invicis-projects.vercel.app)
- **API Backend**: [https://autonomous-agent-api.onrender.com](https://autonomous-agent-api.onrender.com)

Current review checkpoint: authenticated dry-run campaign workflow using fictional fixtures. No real contact collection, paid model calls or outbound delivery. Historical URLs above are not evidence that the reviewed revision is deployed.

## Overview
This platform allows users to instruct an AI autonomous agent with target ICPs and messaging. The bounded LangGraph workflow previews synthetic leads and draft copy and stops before any delivery. See [dry-run controls and evidence](docs/DRY_RUN_SAFETY.md).

## Getting Started Locally

### Prerequisites
- Docker & Docker Compose
- Node.js 20 & Python 3.12 (if running natively)

### Using Docker Compose (Recommended)
You can bring up the entire stack using Docker.

1. Create environment configs:
```bash
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env
```
2. Start the magic:
```bash
make start
# OR simply run
docker-compose up --build
```
3. App will be live at `http://localhost:5173/` and backend at `http://localhost:8000/`.

## Architecture Details
Please view the detailed architectural specifications within the `/docs` folder:
- [System Architecture](./docs/SYSTEM_ARCHITECTURE.md)
- [Agent Workflow](./docs/AGENT_WORKFLOW.md)
- [Deployment Guide](./docs/DEPLOYMENT_GUIDE.md)

## Launching to Production
Follow the **[Production Launch Checklist](./docs/PRODUCTION_LAUNCH_CHECKLIST.md)** exactly before distributing to customers to ensure secure CORS configuration, proper environment proxies, and applied DB migrations.

## Engineering review

| Implementation area | Code or documentation |
| --- | --- |
| Web and API applications | [`apps`](apps) |
| Workflow documentation | [`docs`](docs) |
| Local service topology | [`docker-compose.yml`](docker-compose.yml) |
| Developer commands | [`Makefile`](Makefile) |

Use test leads and draft-only workflows. Review provenance and authorization before any live outreach.

For code review, open a scoped [issue](https://github.com/JSR2406/SALES-GENERATION-AI-AGENT-/issues) or [pull request](https://github.com/JSR2406/SALES-GENERATION-AI-AGENT-/pulls) with a reproducible case and the relevant verification result.

### Frontend dependency audit (2027-01-01)

The original frontend lock had 11 affected packages in the full npm audit (1 critical, 7 high, 3 moderate). Next 14.1.0 was replaced by React-18-compatible Next 15.5.31; Axios 1.23.0, PostCSS 8.5.35 (including its transitive copy), and compatible transitive updates were resolved into the lockfile. The resulting full npm audit reported zero known vulnerabilities at the time of the check. This is a dependency scan, not a guarantee of application security. The remote font request was removed in favor of the existing system-sans layout for offline builds; no agent/provider/outreach workflow changed.

Frontend CI now runs the exact lockfile install, unsuppressed npm audit, TypeScript checks and real production build, replacing placeholder success logs. Backend synthetic tests remain the no-send/account-isolation gate; real service integration, credentials, deployment, and production load still require separate validation.
