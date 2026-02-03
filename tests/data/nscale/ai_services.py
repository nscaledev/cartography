FILES = [
    {"id": "file-1", "name": "training.jsonl"},
]

DATASETS = [
    {
        "id": "dataset-1",
        "name": "dataset-one",
        "project_id": "proj-1",
        "file_id": "file-1",
    },
]

BASE_MODELS = [
    {"id": "base-1", "name": "gpt-base"},
]

JOBS = [
    {
        "id": "job-1",
        "name": "finetune",
        "project_id": "proj-1",
        "dataset_id": "dataset-1",
        "base_model_id": "base-1",
    },
]

JOB_EXPORTS = [
    {"id": "export-1", "name": "export-one"},
]

MODELS = [
    {"id": "model-1", "name": "finetuned-model"},
]

MODEL_ENDPOINTS = [
    {
        "id": "endpoint-1",
        "name": "endpoint-one",
        "project_id": "proj-1",
        "model_id": "model-1",
    },
]
