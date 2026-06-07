# Use a Python base image
FROM python:3.12-slim

# Set user
RUN useradd -m vscode

# Install system dependencies and Node.js
# We need curl and gnupg to install Node.js, and build-essential for some python packages
RUN apt-get update && apt-get install -y \
    curl \
    gnupg \
    build-essential \
    git \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs bubblewrap socat\
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory
WORKDIR /app

# Copy the project files into the container
COPY . /app

# Upgrade pip and install uv
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir uv

# Install Python dependencies using uv
# --system is used because we are in a container and don't need a virtualenv
RUN uv pip install --system -r reqs/requirements.txt

# Install anthropic-ai/sandbox-runtime globally using npm
RUN npm install -g @anthropic-ai/sandbox-runtime
RUN chmod +x $(npm root -g)/@anthropic-ai/sandbox-runtime/vendor/seccomp/x64/apply-seccomp
RUN chmod +x $(npm root -g)/@anthropic-ai/sandbox-runtime/vendor/seccomp/arm64/apply-seccomp
RUN export BWRAP_UNPRIVILEGED=1

# Clean up any unnecessary files
RUN rm -rf ~/.wdm/drivers

# Default command to keep the container running (Dev Containers handle this, 
# but it's good practice for standalone runs)
CMD ["sleep", "infinity"]