# STAGE 1: Pull a fresh Alpine image just to get the apk package manager
FROM alpine:latest AS alpine

# STAGE 2: Build the final n8n image
FROM docker.n8n.io/n8nio/n8n:latest

# Switch to root user to perform system installations
USER root

# Copy the apk binary and its required libraries from the fresh Alpine image
COPY --from=alpine /sbin/apk /sbin/apk
COPY --from=alpine /usr/lib/libapk.so* /usr/lib/

# Now you can use apk to install Python and pip!
RUN apk add --update --no-cache python3 py3-pip build-base libmagic gcc g++ musl-dev linux-headers

# Create a virtual environment for n8n to use
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install Python requirements into the venv
COPY reqs/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt

# Copy project source and configuration
COPY pyproject.toml /home/node/pyproject.toml
COPY src/genai_papers_tool /home/node/src/genai_papers_tool

# Install the project as an editable module into the venv
WORKDIR /home/node
RUN pip install -e .

# Always switch back to the non-root 'node' user for security purposes
USER node