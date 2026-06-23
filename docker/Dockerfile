# Use the official image as the base
FROM prefecthq/prefect:3-python3.12

WORKDIR /app
COPY . /app

# Install your specific requirements
RUN uv pip install --no-cache-dir -r reqs/requirements.txt
# RUN uv pip install --system -r reqs/requirements.txt