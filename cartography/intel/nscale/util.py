from __future__ import annotations

import logging
from typing import Any, Sequence

from httpx import HTTPStatusError

logger = logging.getLogger(__name__)

DOMAIN_SLUGS: dict[str, str] = {
    "Identity": "identity",
    "Regions": "regions",
    "Compute": "compute",
    "Kubernetes": "kubernetes",
    "AI Services": "ai-services",
    "Slurm": "slurm",
}

ENTITY_TYPE_DOMAIN: dict[str, str] = {
    "Organization": "identity",
    "Project": "identity",
    "User": "identity",
    "Group": "identity",
    "Role": "identity",
    "ServiceAccount": "identity",
    "OAuth2Provider": "identity",
    "Quota": "identity",
    "ACL": "identity",
    "Allocation": "identity",
    "ProjectIdentity": "identity",
    "Region": "regions",
    "Network": "regions",
    "SecurityGroup": "regions",
    "FileStorageClass": "regions",
    "FileStorage": "regions",
    "ComputeImage": "regions",
    "Flavor": "regions",
    "ComputeCluster": "compute",
    "ComputeWorkloadPool": "compute",
    "ComputeClusterMachine": "compute",
    "ClusterManager": "kubernetes",
    "KubernetesCluster": "kubernetes",
    "KubernetesWorkloadPool": "kubernetes",
    "VirtualCluster": "kubernetes",
    "Environment": "ai-services",
    "File": "ai-services",
    "Dataset": "ai-services",
    "BaseModel": "ai-services",
    "Job": "ai-services",
    "JobExport": "ai-services",
    "Model": "ai-services",
    "ModelEndpoint": "ai-services",
    "SlurmCluster": "slurm",
}

ENTITY_TYPE_SLUGS: dict[str, str] = {
    "Organization": "organization",
    "Project": "project",
    "User": "user",
    "Group": "group",
    "Role": "role",
    "ServiceAccount": "service-account",
    "OAuth2Provider": "oauth2-provider",
    "Quota": "quota",
    "ACL": "acl",
    "Allocation": "allocation",
    "ProjectIdentity": "project-identity",
    "Region": "region",
    "Network": "network",
    "SecurityGroup": "security-group",
    "FileStorageClass": "file-storage-class",
    "FileStorage": "file-storage",
    "ComputeImage": "compute-image",
    "Flavor": "flavor",
    "ComputeCluster": "compute-cluster",
    "ComputeWorkloadPool": "compute-workload-pool",
    "ComputeClusterMachine": "compute-cluster-machine",
    "ClusterManager": "cluster-manager",
    "KubernetesCluster": "kubernetes-cluster",
    "KubernetesWorkloadPool": "kubernetes-workload-pool",
    "VirtualCluster": "virtual-cluster",
    "Environment": "environment",
    "File": "file",
    "Dataset": "dataset",
    "BaseModel": "base-model",
    "Job": "job",
    "JobExport": "job-export",
    "Model": "model",
    "ModelEndpoint": "model-endpoint",
    "SlurmCluster": "slurm-cluster",
}


def build_nscale_id(entity_type: str, resource_id: str | int | None) -> str | None:
    if resource_id is None:
        return None
    resource_id_str = str(resource_id)
    if resource_id_str.startswith("nscale://"):
        return resource_id_str
    domain = ENTITY_TYPE_DOMAIN.get(entity_type)
    entity_slug = ENTITY_TYPE_SLUGS.get(entity_type)
    if not domain or not entity_slug:
        raise ValueError(f"Unknown entity type: {entity_type}")
    return f"nscale://{domain}/{entity_slug}/{resource_id_str}"


def get_first(mapping: dict[str, Any], keys: list[str]) -> Any | None:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return None


def get_list(mapping: dict[str, Any], keys: list[str]) -> list[Any]:
    value = get_first(mapping, keys)
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def build_depends_on(ids: Sequence[str | None]) -> list[str]:
    return [value for value in ids if value]


def extract_id(item: dict[str, Any], keys: list[str] | None = None) -> str | None:
    if keys is None:
        keys = ["id", "uuid", "uid"]
    value = get_first(item, keys)
    if value is None:
        metadata = item.get("metadata")
        if isinstance(metadata, dict):
            value = get_first(metadata, keys)
    if value is None:
        return None
    return str(value)


def extract_name(item: dict[str, Any], keys: list[str] | None = None) -> str | None:
    if keys is None:
        keys = ["name", "display_name", "displayName", "title"]
    value = get_first(item, keys)
    if value is None:
        metadata = item.get("metadata")
        if isinstance(metadata, dict):
            value = get_first(metadata, keys)
    if value is None:
        return None
    return str(value)


def build_node_payload(
    entity_type: str,
    item: dict[str, Any],
    name_keys: list[str] | None = None,
    parent_id: str | None = None,
    depends_on_ids: Sequence[str | None] | None = None,
) -> dict[str, Any] | None:
    raw_id = extract_id(item)
    if not raw_id:
        return None
    node_id = build_nscale_id(entity_type, raw_id)
    payload: dict[str, Any] = {
        "id": node_id,
        "resource_id": raw_id,
    }
    name = extract_name(item, name_keys)
    if name is not None:
        payload["name"] = name
    if parent_id:
        payload["parent_id"] = parent_id
    if depends_on_ids is not None:
        payload["depends_on_ids"] = build_depends_on(depends_on_ids)
    return payload


def list_or_none(label: str, callable_, *args: Any) -> list[dict[str, Any]] | None:
    try:
        return callable_(*args)
    except HTTPStatusError as exc:
        status_code = exc.response.status_code if exc.response else None
        if status_code in {403, 404}:
            logger.warning(
                "Skipping %s due to %s for %s",
                label,
                status_code,
                exc.request.url if exc.request else "unknown URL",
            )
            return None
        raise
