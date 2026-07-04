FROM docker.n8n.io/n8nio/n8n:latest

USER root

# Install python and pip
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-pip python3-venv && \
    rm -rf /var/lib/apt/lists/*

# Create a directory for the app
WORKDIR /home/node/app

# Copy requirements and install them
COPY reqs/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

USER node