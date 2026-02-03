import logging
import os

import pytest
import httpx

from cartography.intel.nscale import api
from cartography.intel.nscale.client import (
    DEFAULT_COMPUTE_HOST,
    DEFAULT_FINE_TUNING_BASE_URL,
    DEFAULT_IDENTITY_HOST,
    DEFAULT_INFERENCE_BASE_URL,
    DEFAULT_KUBERNETES_HOST,
    DEFAULT_REGION_HOST,
    DEFAULT_SLURM_HOST,
    NscaleClient,
    NscaleClientConfig,
)
from cartography.intel.nscale.util import extract_id


NSCALE_TOKEN = os.environ.get("NSCALE_TOKEN")
logger = logging.getLogger(__name__)


def _first_id(items):
    for item in items:
        item_id = extract_id(item)
        if item_id:
            return item_id
    return None


def _list_or_none(callable_, *args):
    try:
        result = callable_(*args)
    except httpx.HTTPStatusError as exc:  # pragma: no cover - external service variations
        status = exc.response.status_code if exc.response is not None else None
        if status in (403, 404):
            logger.warning("Endpoint not found for %s: %s", callable_.__name__, exc)
            return None
        logger.error("Unable to list %s: %s", callable_.__name__, exc)
        raise
    except Exception as exc:  # pragma: no cover - external service variations
        logger.error("Unable to list %s: %s", callable_.__name__, exc)
        raise
    assert isinstance(result, list)
    return result


def _pick_org(identity_client):
    organizations = _list_or_none(api.list_organizations, identity_client)
    if not organizations:
        return None, None
    for org in organizations:
        org_id = extract_id(org)
        if not org_id:
            continue
        try:
            users = api.list_users(identity_client, org_id)
        except httpx.HTTPStatusError as exc:  # pragma: no cover - external service variations
            logger.error("Unable to list users for org %s: %s", org_id, exc)
            continue
        except Exception as exc:  # pragma: no cover - external service variations
            logger.error("Unable to list users for org %s: %s", org_id, exc)
            continue
        assert isinstance(users, list)
        return org_id, users
    return None, None


@pytest.mark.skipif(not NSCALE_TOKEN, reason="NSCALE_TOKEN not set")
def test_nscale_smoke_all_services():
    identity_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_IDENTITY_HOST",
                DEFAULT_IDENTITY_HOST,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    region_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_REGION_HOST",
                DEFAULT_REGION_HOST,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    compute_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_COMPUTE_HOST",
                DEFAULT_COMPUTE_HOST,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    kubernetes_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_KUBERNETES_HOST",
                DEFAULT_KUBERNETES_HOST,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    slurm_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_SLURM_HOST",
                DEFAULT_SLURM_HOST,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    fine_tuning_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_FINE_TUNING_BASE_URL",
                DEFAULT_FINE_TUNING_BASE_URL,
            ),
            token=NSCALE_TOKEN,
        ),
    )
    inference_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_INFERENCE_BASE_URL",
                DEFAULT_INFERENCE_BASE_URL,
            ),
            token=NSCALE_TOKEN,
        ),
    )

    org_id = None
    project_id = None

    if not org_id:
        users = None
        org_id, users = _pick_org(identity_client)
        if not org_id:
            pytest.skip("No accessible organizations available for Nscale token")
    else:
        users = None

    if not project_id:
        projects = _list_or_none(api.list_projects, identity_client, org_id)
        project_id = _first_id(projects or [])

    if users is None:
        _list_or_none(api.list_users, identity_client, org_id)
    _list_or_none(api.list_groups, identity_client, org_id)
    _list_or_none(api.list_roles, identity_client, org_id)
    _list_or_none(api.list_service_accounts, identity_client, org_id)
    _list_or_none(api.list_oauth2_providers, identity_client, org_id)
    _list_or_none(api.list_quotas, identity_client, org_id)
    _list_or_none(api.list_acls, identity_client, org_id)

    if project_id:
        _list_or_none(api.list_allocations, identity_client, org_id)
        _list_or_none(api.list_project_identities, identity_client, org_id, project_id)

    _list_or_none(api.list_regions, region_client, org_id)
    _list_or_none(api.list_slurm_clusters, slurm_client, org_id)
    _list_or_none(api.list_file_storage_classes, region_client, org_id)
    _list_or_none(api.list_compute_images, region_client, org_id)
    _list_or_none(api.list_flavors, region_client, org_id)

    if project_id:
        _list_or_none(api.list_networks, region_client, org_id, project_id)
        _list_or_none(api.list_security_groups, region_client, org_id, project_id)
        _list_or_none(api.list_file_storages, region_client, org_id, project_id)

        compute_clusters = _list_or_none(api.list_compute_clusters, compute_client, org_id, project_id) or []
        if compute_clusters:
            cluster_id = _first_id(compute_clusters)
            if cluster_id:
                workload_pools = _list_or_none(
                    api.list_compute_workload_pools,
                    compute_client,
                    org_id,
                    project_id,
                    cluster_id,
                ) or []
                # Some APIs allow listing machines without a pool id; exercise that path too.
                _list_or_none(
                    api.list_compute_cluster_machines,
                    compute_client,
                    org_id,
                    project_id,
                    cluster_id,
                )
                if workload_pools:
                    pool_id = _first_id(workload_pools)
                    if pool_id:
                        _list_or_none(
                            api.list_compute_cluster_machines,
                            compute_client,
                            org_id,
                            project_id,
                            cluster_id,
                            pool_id,
                        )

        _list_or_none(api.list_cluster_managers, kubernetes_client, org_id, project_id)
        kubernetes_clusters = _list_or_none(
            api.list_kubernetes_clusters,
            kubernetes_client,
            org_id,
            project_id,
        ) or []
        if kubernetes_clusters:
            k8s_cluster_id = _first_id(kubernetes_clusters)
            if k8s_cluster_id:
                _list_or_none(
                    api.list_kubernetes_workload_pools,
                    kubernetes_client,
                    org_id,
                    project_id,
                    k8s_cluster_id,
                )
                _list_or_none(
                    api.list_virtual_clusters,
                    kubernetes_client,
                    org_id,
                    project_id,
                    k8s_cluster_id,
                )

    _list_or_none(api.list_files, fine_tuning_client, org_id)
    _list_or_none(api.list_datasets, fine_tuning_client, org_id)
    _list_or_none(api.list_base_models, fine_tuning_client)
    jobs = _list_or_none(api.list_jobs, fine_tuning_client, org_id) or []
    if jobs:
        job_id = _first_id(jobs)
        if job_id:
            _list_or_none(api.list_job_exports, fine_tuning_client, job_id)
    _list_or_none(api.list_models, inference_client)
    _list_or_none(api.list_model_endpoints, inference_client, org_id)
