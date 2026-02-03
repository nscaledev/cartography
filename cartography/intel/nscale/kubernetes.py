import logging
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.identity import NscaleIdentityContext
from cartography.intel.nscale import transform_kubernetes
from cartography.intel.nscale.util import build_nscale_id, list_or_none
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.kubernetes import (
    NscaleClusterManagerSchema,
    NscaleKubernetesClusterSchema,
    NscaleKubernetesWorkloadPoolSchema,
    NscaleVirtualClusterSchema,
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
    kubernetes_client: NscaleClient,
    context: NscaleIdentityContext,
    update_tag: int,
    common_job_parameters: dict[str, Any],
) -> dict[str, list[str]]:
    logger.info("Starting Nscale kubernetes sync")

    cluster_managers: list[dict[str, Any]] = []
    clusters: list[dict[str, Any]] = []
    workload_pools: list[dict[str, Any]] = []
    virtual_clusters: list[dict[str, Any]] = []
    virtual_clusters_by_project: dict[str, list[str]] = {}

    for org_id, project_id in context.project_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        project_node_id = build_nscale_id("Project", project_id)
        if org_node_id is None or project_node_id is None:
            continue

        managers_raw = list_or_none(
            "cluster managers",
            api.list_cluster_managers,
            kubernetes_client,
            org_id,
            project_id,
        )
        manager_payloads = []
        if managers_raw:
            manager_payloads = transform_kubernetes.transform_cluster_managers(
                org_node_id,
                project_node_id,
                managers_raw,
            )
            cluster_managers.extend(manager_payloads)
        manager_lookup = {payload["resource_id"]: payload["id"] for payload in manager_payloads}

        clusters_raw = list_or_none(
            "kubernetes clusters",
            api.list_kubernetes_clusters,
            kubernetes_client,
            org_id,
            project_id,
        )
        if not clusters_raw:
            continue
        cluster_payloads = transform_kubernetes.transform_kubernetes_clusters(
            org_node_id,
            project_node_id,
            manager_lookup,
            clusters_raw,
        )
        clusters.extend(cluster_payloads)

        for cluster_payload in cluster_payloads:
            cluster_id = cluster_payload["resource_id"]
            pools_raw = list_or_none(
                "kubernetes workload pools",
                api.list_kubernetes_workload_pools,
                kubernetes_client,
                org_id,
                project_id,
                cluster_id,
            )
            if pools_raw:
                workload_pools.extend(
                    transform_kubernetes.transform_kubernetes_workload_pools(
                        cluster_payload,
                        pools_raw,
                    ),
                )

            virtual_clusters_raw = list_or_none(
                "virtual clusters",
                api.list_virtual_clusters,
                kubernetes_client,
                org_id,
                project_id,
                cluster_id,
            )
            if virtual_clusters_raw:
                vcluster_payloads = transform_kubernetes.transform_virtual_clusters(
                    org_node_id,
                    project_node_id,
                    cluster_payload,
                    virtual_clusters_raw,
                )
                if vcluster_payloads:
                    virtual_clusters.extend(vcluster_payloads)
                    virtual_clusters_by_project.setdefault(project_id, []).extend(
                        payload["id"] for payload in vcluster_payloads
                    )

    _load_nodes(neo4j_session, NscaleClusterManagerSchema(), cluster_managers, update_tag)
    _load_nodes(neo4j_session, NscaleKubernetesClusterSchema(), clusters, update_tag)
    _load_nodes(neo4j_session, NscaleKubernetesWorkloadPoolSchema(), workload_pools, update_tag)
    _load_nodes(neo4j_session, NscaleVirtualClusterSchema(), virtual_clusters, update_tag)

    for schema in (
        NscaleClusterManagerSchema(),
        NscaleKubernetesClusterSchema(),
        NscaleKubernetesWorkloadPoolSchema(),
        NscaleVirtualClusterSchema(),
    ):
        GraphJob.from_node_schema(schema, common_job_parameters).run(neo4j_session)

    logger.info("Completed Nscale kubernetes sync")
    return virtual_clusters_by_project
