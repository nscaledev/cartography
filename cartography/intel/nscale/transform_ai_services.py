from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import (
    build_depends_on,
    build_nscale_id,
    build_node_payload,
    get_first,
    get_list,
)


def transform_environments(
    organization_ids: list[str],
    project_ids: list[tuple[str, str]],
    virtual_clusters_by_project: dict[str, list[str]] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], str | None]:
    environments: list[dict[str, Any]] = []
    env_by_project: dict[str, dict[str, Any]] = {}

    for org_id, project_id in project_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        project_node_id = build_nscale_id("Project", project_id)
        virtual_clusters = []
        if virtual_clusters_by_project and project_id in virtual_clusters_by_project:
            virtual_clusters = virtual_clusters_by_project[project_id]
        depends_on = build_depends_on([org_node_id, project_node_id, *virtual_clusters])
        env_payload = build_node_payload(
            "Environment",
            {"id": f"default-{project_id}", "name": "default"},
            parent_id=project_node_id,
            depends_on_ids=depends_on,
        )
        if env_payload:
            environments.append(env_payload)
            env_by_project[project_id] = env_payload

    default_env_id = environments[0]["id"] if environments else None

    return environments, env_by_project, default_env_id


def transform_files(
    org_node_id: str,
    files_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    files: list[dict[str, Any]] = []
    for file_obj in files_raw:
        payload = build_node_payload(
            "File",
            file_obj,
            depends_on_ids=[org_node_id],
        )
        if payload:
            files.append(payload)
    return files


def transform_datasets(
    org_node_id: str,
    env_by_project: dict[str, dict[str, Any]],
    default_env_id: str | None,
    datasets_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    datasets: list[dict[str, Any]] = []
    for dataset in datasets_raw:
        project_id = get_first(dataset, ["project_id", "projectId"])
        env = env_by_project.get(str(project_id)) if project_id else None
        parent_id = env["id"] if env else default_env_id
        file_ids = [
            build_nscale_id("File", ref)
            for ref in get_list(dataset, ["file_id", "fileId", "training_file_id", "trainingFileId"])
        ]
        depends_on = build_depends_on([org_node_id, parent_id, *file_ids])
        payload = build_node_payload(
            "Dataset",
            dataset,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            datasets.append(payload)
    return datasets


def transform_base_models(
    org_node_id: str,
    base_models_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    base_models: list[dict[str, Any]] = []
    for base_model in base_models_raw:
        payload = build_node_payload(
            "BaseModel",
            base_model,
            depends_on_ids=[org_node_id],
        )
        if payload:
            base_models.append(payload)
    return base_models


def transform_jobs(
    org_node_id: str,
    env_by_project: dict[str, dict[str, Any]],
    default_env_id: str | None,
    jobs_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for job in jobs_raw:
        project_id = get_first(job, ["project_id", "projectId"])
        env = env_by_project.get(str(project_id)) if project_id else None
        parent_id = env["id"] if env else default_env_id
        dataset_id = get_first(job, ["dataset_id", "datasetId"])
        base_model_id = get_first(job, ["base_model_id", "baseModelId"])
        depends_on = build_depends_on(
            [
                org_node_id,
                parent_id,
                build_nscale_id("Dataset", dataset_id) if dataset_id else None,
                build_nscale_id("BaseModel", base_model_id) if base_model_id else None,
            ],
        )
        payload = build_node_payload(
            "Job",
            job,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            jobs.append(payload)
    return jobs


def transform_job_exports(
    jobs: list[dict[str, Any]],
    exports_by_job_id: dict[str, list[dict[str, Any]]],
    default_env_id: str | None,
) -> list[dict[str, Any]]:
    job_exports: list[dict[str, Any]] = []
    for job in jobs:
        job_id = job["resource_id"]
        parent_id = job.get("parent_id") or default_env_id
        for export in exports_by_job_id.get(job_id, []):
            depends_on = build_depends_on(
                [
                    build_nscale_id("Job", job_id),
                    parent_id,
                ],
            )
            payload = build_node_payload(
                "JobExport",
                export,
                parent_id=parent_id,
                depends_on_ids=depends_on,
            )
            if payload:
                job_exports.append(payload)
    return job_exports


def transform_models(models_raw: list[dict[str, Any]]) -> list[dict[str, Any]]:
    models: list[dict[str, Any]] = []
    for model in models_raw:
        payload = build_node_payload("Model", model, depends_on_ids=[])
        if payload:
            models.append(payload)
    return models


def transform_model_endpoints(
    org_node_id: str,
    env_by_project: dict[str, dict[str, Any]],
    default_env_id: str | None,
    endpoints_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    model_endpoints: list[dict[str, Any]] = []
    for endpoint in endpoints_raw:
        project_id = get_first(endpoint, ["project_id", "projectId"])
        env = env_by_project.get(str(project_id)) if project_id else None
        parent_id = env["id"] if env else default_env_id
        model_id = get_first(endpoint, ["model_id", "modelId"])
        depends_on = build_depends_on(
            [
                org_node_id,
                parent_id,
                build_nscale_id("Model", model_id) if model_id else None,
            ],
        )
        payload = build_node_payload(
            "ModelEndpoint",
            endpoint,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            model_endpoints.append(payload)
    return model_endpoints
