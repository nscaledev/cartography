from __future__ import annotations

from typing import Any

import httpx

from cartography.intel.nscale.client import NscaleClient

# NOTE: Endpoint paths are based on published Nscale API patterns. Adjust if needed.


def list_organizations(client: NscaleClient) -> list[dict[str, Any]]:
    return client.collect_paginated("/api/v1/organizations")


def get_organization(client: NscaleClient, organization_id: str) -> dict[str, Any]:
    return client.get_json(f"/api/v1/organizations/{organization_id}")


def list_projects(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/projects")


def list_users(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/users")


def list_groups(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/groups")


def list_roles(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/roles")


def list_service_accounts(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    try:
        return client.collect_paginated(
            f"/api/v1/organizations/{organization_id}/service-accounts",
        )
    except httpx.HTTPStatusError as exc:
        if exc.response is not None and exc.response.status_code in (403, 404):
            return []
        raise


def list_oauth2_providers(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/oauth2/providers",
    )


def list_quotas(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/quotas")


def list_acls(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/acls")


def list_allocations(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/allocations",
    )


def list_project_identities(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/identities",
    )


def list_regions(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/regions")
    return client.collect_paginated("/api/v1/regions")


def list_networks(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/networks",
    )


def list_security_groups(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/security-groups",
    )


def list_file_storage_classes(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(
            f"/api/v1/organizations/{organization_id}/file-storage-classes",
        )
    return client.collect_paginated("/api/v1/file-storage-classes")


def list_file_storages(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/file-storages",
    )


def list_compute_images(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(
            f"/api/v1/organizations/{organization_id}/compute-images",
        )
    return client.collect_paginated("/api/v1/compute-images")


def list_flavors(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/flavors")
    return client.collect_paginated("/api/v1/flavors")


def list_compute_clusters(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/compute-clusters",
    )


def list_compute_workload_pools(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
    compute_cluster_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/compute-clusters/{compute_cluster_id}/workload-pools",
    )


def list_compute_cluster_machines(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
    compute_cluster_id: str,
    workload_pool_id: str | None = None,
) -> list[dict[str, Any]]:
    if workload_pool_id:
        return client.collect_paginated(
            f"/api/v1/organizations/{organization_id}/projects/{project_id}/compute-clusters/{compute_cluster_id}/workload-pools/{workload_pool_id}/machines",
        )
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/compute-clusters/{compute_cluster_id}/machines",
    )


def list_cluster_managers(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/cluster-managers",
    )


def list_kubernetes_clusters(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/kubernetes/clusters",
    )


def list_kubernetes_workload_pools(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
    cluster_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/kubernetes/clusters/{cluster_id}/workload-pools",
    )


def list_virtual_clusters(
    client: NscaleClient,
    organization_id: str,
    project_id: str,
    cluster_id: str,
) -> list[dict[str, Any]]:
    return client.collect_paginated(
        f"/api/v1/organizations/{organization_id}/projects/{project_id}/kubernetes/clusters/{cluster_id}/virtual-clusters",
    )


def list_files(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/files")
    return client.collect_paginated("/api/v1/files")


def list_datasets(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/datasets")
    return client.collect_paginated("/api/v1/datasets")


def list_base_models(client: NscaleClient) -> list[dict[str, Any]]:
    return client.collect_paginated("/api/v1/base-models")


def list_jobs(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/jobs")
    return client.collect_paginated("/api/v1/jobs")


def list_job_exports(client: NscaleClient, job_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/jobs/{job_id}/exports")


def list_models(client: NscaleClient) -> list[dict[str, Any]]:
    return client.collect_paginated("/api/v1/models")


def list_model_endpoints(client: NscaleClient, organization_id: str | None = None) -> list[dict[str, Any]]:
    if organization_id:
        return client.collect_paginated(f"/api/v1/organizations/{organization_id}/endpoints")
    return client.collect_paginated("/api/v1/endpoints")


def list_slurm_clusters(client: NscaleClient, organization_id: str) -> list[dict[str, Any]]:
    return client.collect_paginated(f"/api/v1/organizations/{organization_id}/clusters")
