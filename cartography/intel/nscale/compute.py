import logging
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.identity import NscaleIdentityContext
from cartography.intel.nscale import transform_compute
from cartography.intel.nscale.util import build_nscale_id, list_or_none
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.compute import (
    NscaleComputeClusterMachineSchema,
    NscaleComputeClusterSchema,
    NscaleComputeWorkloadPoolSchema,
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
    compute_client: NscaleClient,
    context: NscaleIdentityContext,
    update_tag: int,
    common_job_parameters: dict[str, Any],
) -> None:
    logger.info("Starting Nscale compute sync")

    clusters: list[dict[str, Any]] = []
    pools: list[dict[str, Any]] = []
    machines: list[dict[str, Any]] = []

    for org_id, project_id in context.project_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        project_node_id = build_nscale_id("Project", project_id)
        if org_node_id is None or project_node_id is None:
            continue

        clusters_raw = list_or_none(
            "compute clusters",
            api.list_compute_clusters,
            compute_client,
            org_id,
            project_id,
        )
        if not clusters_raw:
            continue
        cluster_payloads = transform_compute.transform_compute_clusters(
            org_node_id,
            project_node_id,
            clusters_raw,
        )
        clusters.extend(cluster_payloads)

        for cluster_payload in cluster_payloads:
            cluster_id = cluster_payload["resource_id"]
            pools_raw = list_or_none(
                "compute workload pools",
                api.list_compute_workload_pools,
                compute_client,
                org_id,
                project_id,
                cluster_id,
            )
            if not pools_raw:
                continue
            pool_payloads = transform_compute.transform_compute_workload_pools(
                cluster_payload,
                pools_raw,
            )
            pools.extend(pool_payloads)

            for pool_payload in pool_payloads:
                pool_id = pool_payload["resource_id"]
                machines_raw = list_or_none(
                    "compute cluster machines",
                    api.list_compute_cluster_machines,
                    compute_client,
                    org_id,
                    project_id,
                    cluster_id,
                    pool_id,
                )
                if not machines_raw:
                    continue
                machines.extend(
                    transform_compute.transform_compute_cluster_machines(
                        pool_payload,
                        machines_raw,
                    ),
                )

    _load_nodes(neo4j_session, NscaleComputeClusterSchema(), clusters, update_tag)
    _load_nodes(neo4j_session, NscaleComputeWorkloadPoolSchema(), pools, update_tag)
    _load_nodes(neo4j_session, NscaleComputeClusterMachineSchema(), machines, update_tag)

    for schema in (
        NscaleComputeClusterSchema(),
        NscaleComputeWorkloadPoolSchema(),
        NscaleComputeClusterMachineSchema(),
    ):
        GraphJob.from_node_schema(schema, common_job_parameters).run(neo4j_session)

    logger.info("Completed Nscale compute sync")
