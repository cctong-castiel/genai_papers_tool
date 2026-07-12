# genai_papers_tool

## build conda environment

```
conda create -n genai_papers python=3.12
```

```
pip install uv
uv pip install -r requirements.txt
```

## Run n8n pipeline
- Run n8n resources using docker
```
cd n8n-compose
docker compose up -d -build
```
```
docker compose down
```

- UI for n8n
![1783859013268](assets/imgs/n8n_ui.png)