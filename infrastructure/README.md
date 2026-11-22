# Infrastructure Roadmap

This directory is designated for containerization, local orchestration, and production deployment configurations for AgentShield.

## Future Plans

- **Docker:**
  - `Dockerfile.backend`: Multi-stage build for FastAPI backend.
  - `Dockerfile.frontend`: Multi-stage build using Node.js for Vite build and Nginx for static serving.
- **Docker Compose:**
  - `docker-compose.yml`: Local multi-service orchestration (Backend, Frontend, and future infrastructure services).
- **Reverse Proxy / Gateway:**
  - Nginx / Envoy configuration for unified routing, rate limiting, and SSL termination.
- **CI/CD:**
  - Workflows for automated linting, testing, image building, and deployment checks.
