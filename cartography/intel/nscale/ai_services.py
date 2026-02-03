import logging
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.identity import NscaleIdentityContext
from cartography.intel.nscale import transform_ai_services
from cartography.intel.nscale.util import build_nscale_id, list_or_none
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.ai_services import (
    NscaleBaseModelSchema,
    NscaleDatasetSchema,
    NscaleEnvironmentSchema,
    NscaleFileSchema,
    NscaleJobExportSchema,
    NscaleJobSchema,
    NscaleModelEndpointSchema,
    NscaleModelSchema,
)
from cartography.util import timeit

logger = logging.getLogger(__name__)


def _load_nodes(
    neo4j_session: neo4j.Session,
    schema: CartographyNodeSchema,
    data: list[dict[str, Any]],
    update_tag: int,
) -> None:
    if not data:
        return
    load(neo4j_session, schema, data, lastupdated=update_tag)


@timeit
def sync(
    neo4j_session: neo4j.Session,
    fine_tuning_client: NscaleClient,
    inference_client: NscaleClient,
    context: NscaleIdentityContext,
    update_tag: int,
    common_job_parameters: dict[str, Any],
    virtual_clusters_by_project: dict[str, list[str]] | None = None,
) -> None:
    logger.info("Starting Nscale AI services sync")

    environments: list[dict[str, Any]] = []
    files: list[dict[str, Any]] = []
    datasets: list[dict[str, Any]] = []
    base_models: list[dict[str, Any]] = []
    jobs: list[dict[str, Any]] = []
    job_exports: list[dict[str, Any]] = []
    models: list[dict[str, Any]] = []
    model_endpoints: list[dict[str, Any]] = []

    environments, env_by_project, default_env_id = transform_ai_services.transform_environments(
        context.organization_ids,
        context.project_ids,
        virtual_clusters_by_project,
    )

    for org_id in context.organization_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue

        files_raw = list_or_none("files", api.list_files, fine_tuning_client, org_id)
        if files_raw:
            files.extend(transform_ai_services.transform_files(org_node_id, files_raw))

        datasets_raw = list_or_none("datasets", api.list_datasets, fine_tuning_client, org_id)
        if datasets_raw:
            datasets.extend(
                transform_ai_services.transform_datasets(
                    org_node_id,
                    env_by_project,
                    default_env_id,
                    datasets_raw,
                ),
            )

        base_models_raw = list_or_none("base models", api.list_base_models, fine_tuning_client)
        if base_models_raw:
            base_models.extend(
                transform_ai_services.transform_base_models(
                    org_node_id,
                    base_models_raw,
                ),
            )

        jobs_raw = list_or_none("jobs", api.list_jobs, fine_tuning_client, org_id)
        if jobs_raw:
            jobs.extend(
                transform_ai_services.transform_jobs(
                    org_node_id,
                    env_by_project,
                    default_env_id,
                    jobs_raw,
                ),
            )

    exports_by_job_id = {}
    for job in jobs:
        job_id = job["resource_id"]
        exports_by_job_id[job_id] = list_or_none(
            "job exports",
            api.list_job_exports,
            fine_tuning_client,
            job_id,
        ) or []

    job_exports.extend(
        transform_ai_services.transform_job_exports(
            jobs,
            exports_by_job_id,
            default_env_id,
        ),
    )

    models_raw = list_or_none("models", api.list_models, inference_client)
    if models_raw:
        models.extend(transform_ai_services.transform_models(models_raw))

    for org_id in context.organization_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue
        model_endpoints.extend(
            transform_ai_services.transform_model_endpoints(
                org_node_id,
                env_by_project,
                default_env_id,
                list_or_none(
                    "model endpoints",
                    api.list_model_endpoints,
                    inference_client,
                    org_id,
                )
                or [],
            ),
        )

    _load_nodes(neo4j_session, NscaleEnvironmentSchema(), environments, update_tag)
    _load_nodes(neo4j_session, NscaleFileSchema(), files, update_tag)
    _load_nodes(neo4j_session, NscaleDatasetSchema(), datasets, update_tag)
    _load_nodes(neo4j_session, NscaleBaseModelSchema(), base_models, update_tag)
    _load_nodes(neo4j_session, NscaleJobSchema(), jobs, update_tag)
    _load_nodes(neo4j_session, NscaleJobExportSchema(), job_exports, update_tag)
    _load_nodes(neo4j_session, NscaleModelSchema(), models, update_tag)
    _load_nodes(neo4j_session, NscaleModelEndpointSchema(), model_endpoints, update_tag)

    for schema in (
        NscaleEnvironmentSchema(),
        NscaleFileSchema(),
        NscaleDatasetSchema(),
        NscaleBaseModelSchema(),
        NscaleJobSchema(),
        NscaleJobExportSchema(),
        NscaleModelSchema(),
        NscaleModelEndpointSchema(),
    ):
        GraphJob.from_node_schema(schema, common_job_parameters).run(neo4j_session)

    logger.info("Completed Nscale AI services sync")
