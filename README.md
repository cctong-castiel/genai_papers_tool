# genai_papers_tool

## Architecture
![architecture diagram](assets/imgs/architecture_gemini-4-neon.png)

## Build conda environment

```Shell
conda create -n genai_papers python=3.12
```

```Shell
pip install uv
uv pip install -r reqs/requirements.txt
```

## Build python module

```Shell
python -m build
pip install -e .
```

## Pre-requisites

- Activate the conda environment
- Open Neo4j graph database
- Starts n8n

## Run n8n pipeline

- Run n8n resources using docker

```Shell
cd n8n-compose
docker compose up -d -build
```

```Shell
docker compose down
```

- UI for n8n
  ![1783859013268](assets/imgs/n8n_ui.png)

## Run local pipelines

- Run genai_papers_tool.pipelines.graph_qa_chain

```Shell
python -m genai_papers_tool.pipelines.graph_qa_chain
```

- Run genai_papers_tool.pipelines.data_preparation_n8n

```Shell
python -m genai_papers_tool.pipelines.data_preparation_n8n
```

## Langfuse dataset and run evaluation

- Run Langfuse dataset (arxiv_dataset)

```Shell
python -m genai_papers_tool.eval.langfuse_dataset --filename langfuse_eval_dataset --dataset_name arxiv_dataset
```

- Run Langfuse dataset (arxiv_test)

```Shell
python -m genai_papers_tool.eval.langfuse_dataset --filename langfuse_test_dataset --dataset_name arxiv_test
```

- Run Langfuse evaluation

```Shell
python -m genai_papers_tool.eval.run_evaluation --dataset_name arxiv_dataset --prompt_name graph_qa_prompt --prompt_version 2
```

## Langfuse query performance testing

- Run graph query performance testing

```Shell
python tests/graph_query_performance_test.py --prompt_name graph_qa_prompt --prompt_version 2 
```