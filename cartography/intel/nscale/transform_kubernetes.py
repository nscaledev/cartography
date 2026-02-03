from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import build_nscale_id, build_node_payload, get_first


def transform_cluster_managers(
    org_node_id: str,
    project_node_id: str,
    managers_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    managers: list[dict[str, Any]] = []
    for manager in managers_raw:
        region_id = get_first(manager, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        payload = build_node_payload(
            "ClusterManager",
            manager,
            parent_id=parent_id,
            depends_on_ids=[org_node_id, project_node_id, parent_id],
        )
        if payload:
            managers.append(payload)
    return managers


def transform_kubernetes_clusters(
    org_node_id: str,
    project_node_id: str,
    manager_lookup: dict[str, str],
    clusters_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for cluster in clusters_raw:
        manager_id = get_first(
            cluster,
            ["cluster_manager_id", "clusterManagerId", "manager_id", "managerId"],
        )
        parent_id = manager_lookup.get(str(manager_id)) if manager_id else None
        region_id = get_first(cluster, ["region_id", "regionId"])
        flavor_id = get_first(cluster, ["flavor_id", "flavorId"])
        depends_on = [
            org_node_id,
            project_node_id,
            build_nscale_id("Region", region_id) if region_id else None,
            parent_id,
            build_nscale_id("Flavor", flavor_id) if flavor_id else None,
        ]
        payload = build_node_payload(
            "KubernetesCluster",
            cluster,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            clusters.append(payload)
    return clusters


def transform_kubernetes_workload_pools(
    cluster_payload: dict[str, Any],
    pools_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    pools: list[dict[str, Any]] = []
    for pool in pools_raw:
        pool_flavor_id = get_first(pool, ["flavor_id", "flavorId"])
        depends_on = [
            cluster_payload["id"],
            build_nscale_id("Flavor", pool_flavor_id) if pool_flavor_id else None,
        ]
        payload = build_node_payload(
            "KubernetesWorkloadPool",
            pool,
            parent_id=cluster_payload["id"],
            depends_on_ids=depends_on,
        )
        if payload:
            pools.append(payload)
    return pools


def transform_virtual_clusters(
    org_node_id: str,
    project_node_id: str,
    cluster_payload: dict[str, Any],
    virtual_clusters_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    virtual_clusters: list[dict[str, Any]] = []
    for vcluster in virtual_clusters_raw:
        depends_on = [org_node_id, project_node_id, cluster_payload["id"]]
        payload = build_node_payload(
            "VirtualCluster",
            vcluster,
            parent_id=cluster_payload["id"],
            depends_on_ids=depends_on,
        )
        if payload:
            virtual_clusters.append(payload)
    return virtual_clusters
