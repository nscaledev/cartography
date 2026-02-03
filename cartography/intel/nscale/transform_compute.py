from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import build_nscale_id, build_node_payload, get_first


def transform_compute_clusters(
    org_node_id: str,
    project_node_id: str,
    clusters_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for cluster in clusters_raw:
        region_id = get_first(cluster, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        network_id = get_first(cluster, ["network_id", "networkId"])
        depends_on = [
            org_node_id,
            project_node_id,
            parent_id,
            build_nscale_id("Network", network_id) if network_id else None,
        ]
        payload = build_node_payload(
            "ComputeCluster",
            cluster,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            clusters.append(payload)
    return clusters


def transform_compute_workload_pools(
    cluster_payload: dict[str, Any],
    pools_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    pools: list[dict[str, Any]] = []
    for pool in pools_raw:
        flavor_id = get_first(pool, ["flavor_id", "flavorId"])
        image_id = get_first(pool, ["image_id", "imageId", "compute_image_id"])
        security_group_id = get_first(pool, ["security_group_id", "securityGroupId"])
        pool_depends = [
            cluster_payload["id"],
            build_nscale_id("Flavor", flavor_id) if flavor_id else None,
            build_nscale_id("ComputeImage", image_id) if image_id else None,
            build_nscale_id("SecurityGroup", security_group_id) if security_group_id else None,
        ]
        pool_payload = build_node_payload(
            "ComputeWorkloadPool",
            pool,
            parent_id=cluster_payload["id"],
            depends_on_ids=pool_depends,
        )
        if pool_payload:
            pools.append(pool_payload)
    return pools


def transform_compute_cluster_machines(
    pool_payload: dict[str, Any],
    machines_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    machines: list[dict[str, Any]] = []
    for machine in machines_raw:
        machine_flavor_id = get_first(machine, ["flavor_id", "flavorId"])
        machine_image_id = get_first(machine, ["image_id", "imageId"])
        machine_depends = [
            build_nscale_id("Flavor", machine_flavor_id) if machine_flavor_id else None,
            build_nscale_id("ComputeImage", machine_image_id) if machine_image_id else None,
        ]
        machine_payload = build_node_payload(
            "ComputeClusterMachine",
            machine,
            parent_id=pool_payload["id"],
            depends_on_ids=machine_depends,
        )
        if machine_payload:
            machines.append(machine_payload)
    return machines
