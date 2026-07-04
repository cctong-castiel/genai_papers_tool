# genai_papers_tool

## build conda environment

```
conda create -n genai_papers python=3.12
```

```
pip install uv
uv pip install -r requirements.txt
```

## Run prefect deployment

```
prefect server start
```

```
prefect worker start --pool "genai-papers-tool-pool"
```

```
prefect deploy --prefect-file prefect.yaml
```

```
prefect deployment run 'genai_paper_data_preparation_flow/data_preparation_deployment'
```

### code scans

- Snyk Code Scan

```
snyk auth
```

```
snyk code test --json-file-output=scan_results/sn
yk/snyk_results.json
```
