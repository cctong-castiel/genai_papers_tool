FROM python:3.12-slim
WORKDIR /app
COPY . /app

RUN pip install --upgrade pip
RUN rm -rf ~/.wdm/drivers
RUN pip install uv
RUN uv pip install --system -r reqs/requirements.txt