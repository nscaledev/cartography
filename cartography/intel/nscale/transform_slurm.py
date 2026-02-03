from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import build_depends_on, build_nscale_id, get_first


def transform_slurm_clusters(
    org_node_id: str,
    clusters_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for cluster in clusters_raw:
        metadata_value = cluster.get("metadata")
        metadata: dict[str, Any] = metadata_value if isinstance(metadata_value, dict) else {}
        spec_value = cluster.get("spec")
        spec: dict[str, Any] = spec_value if isinstance(spec_value, dict) else {}

        raw_id = get_first(cluster, ["id", "uid", "uuid"]) or get_first(
            metadata,
            ["id", "uid", "uuid"],
        )
        if not raw_id:
            continue

        name = get_first(cluster, ["name", "display_name", "displayName"]) or get_first(
            metadata,
            ["name", "display_name", "displayName"],
        )
        project_id = get_first(metadata, ["project_id", "projectId"])
        region_id = get_first(spec, ["region_id", "regionId"]) or get_first(
            cluster,
            ["region_id", "regionId"],
        )
        parent_id = build_nscale_id("Region", region_id) if region_id else None

        depends_on_ids = build_depends_on(
            [
                org_node_id,
                build_nscale_id("Project", project_id) if project_id else None,
                parent_id,
            ],
        )

        payload: dict[str, Any] = {
            "id": build_nscale_id("SlurmCluster", raw_id),
            "resource_id": str(raw_id),
            "depends_on_ids": depends_on_ids,
        }
        if name is not None:
            payload["name"] = name
        if parent_id:
            payload["parent_id"] = parent_id

        clusters.append(payload)

    return clusters
