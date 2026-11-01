# ==============================================================================
# Dockerfile for n8n Engine Service (based on n8n-compose/docker-compose.yaml)
# Build from repository root:
#   docker build --platform linux/amd64 -t <ECR_REPO_N8N>:latest -f n8n-compose/Dockerfile .
# ==============================================================================

FROM ghcr.io/n8n-io/n8n:latest

USER root

# Create directories and copy project files referenced in docker-compose.yaml volumes
RUN mkdir -p /home/node/.n8n /files /home/node/n8n-scripts /home/node/src

COPY --chown=node:node n8n-compose/local-files/ /files/
COPY --chown=node:node n8n-compose/ /home/node/n8n-scripts/
COPY --chown=node:node src/ /home/node/src/
COPY --chown=node:node pyproject.toml /home/node/pyproject.toml
COPY --chown=node:node papers.db /home/node/papers.db

RUN chown -R node:node /home/node /files

# Default environment variables from docker-compose.yaml (can be overridden at runtime/K8s)
ENV N8N_RUNNERS_ENABLED=false \
    N8N_RUNNERS_MODE=external \
    N8N_RUNNERS_BROKER_LISTEN_ADDRESS=0.0.0.0 \
    N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true \
    N8N_PORT=5678 \
    N8N_PROTOCOL=https \
    NODE_ENV=production \
    N8N_RESTRICT_FILE_ACCESS_TO=/files \
    N8N_RUNNERS_TASK_TIMEOUT=900

# Expose n8n web port (5678) and task runner broker port (5679)
EXPOSE 5678 5679

WORKDIR /home/node
USER node
