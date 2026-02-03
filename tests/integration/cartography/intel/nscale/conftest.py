import pytest

import cartography.intel.nscale.identity as identity_module
import cartography.intel.nscale.regions as regions_module
from cartography.intel.nscale import api as nscale_api
from cartography.intel.nscale.client import NscaleClient, NscaleClientConfig
import tests.data.nscale.identity as identity_data
import tests.data.nscale.regions as regions_data

TEST_UPDATE_TAG = 123456789


def _make_client() -> NscaleClient:
    return NscaleClient(NscaleClientConfig(base_url="https://example.com", token="token"))


def _return(value):
    return lambda *args, **kwargs: value


@pytest.fixture()
def nscale_clients():
    return {
        "identity": _make_client(),
        "region": _make_client(),
        "compute": _make_client(),
        "kubernetes": _make_client(),
        "slurm": _make_client(),
        "fine_tuning": _make_client(),
        "inference": _make_client(),
    }


@pytest.fixture()
def nscale_common_job_parameters():
    return {"UPDATE_TAG": TEST_UPDATE_TAG}


@pytest.fixture()
def nscale_identity_context(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
):
    monkeypatch.setattr(nscale_api, "get_organization", _return(identity_data.ORGANIZATIONS[0]))
    monkeypatch.setattr(nscale_api, "list_projects", _return(identity_data.PROJECTS))
    monkeypatch.setattr(nscale_api, "list_users", _return(identity_data.USERS))
    monkeypatch.setattr(nscale_api, "list_groups", _return(identity_data.GROUPS))
    monkeypatch.setattr(nscale_api, "list_roles", _return(identity_data.ROLES))
    monkeypatch.setattr(nscale_api, "list_service_accounts", _return(identity_data.SERVICE_ACCOUNTS))
    monkeypatch.setattr(nscale_api, "list_oauth2_providers", _return(identity_data.OAUTH2_PROVIDERS))
    monkeypatch.setattr(nscale_api, "list_quotas", _return(identity_data.QUOTAS))
    monkeypatch.setattr(nscale_api, "list_acls", _return(identity_data.ACLS))
    monkeypatch.setattr(nscale_api, "list_allocations", _return(identity_data.ALLOCATIONS))
    monkeypatch.setattr(nscale_api, "list_project_identities", _return(identity_data.PROJECT_IDENTITIES))

    return identity_module.sync(
        neo4j_session,
        nscale_clients["identity"],
        nscale_clients["region"],
        TEST_UPDATE_TAG,
        nscale_common_job_parameters,
        organization_ids=["org-1"],
    )


@pytest.fixture()
def nscale_regions_loaded(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
):
    monkeypatch.setattr(nscale_api, "list_regions", _return(regions_data.REGIONS))
    monkeypatch.setattr(nscale_api, "list_file_storage_classes", _return([]))
    monkeypatch.setattr(nscale_api, "list_compute_images", _return([]))
    monkeypatch.setattr(nscale_api, "list_flavors", _return([]))
    monkeypatch.setattr(nscale_api, "list_networks", _return([]))
    monkeypatch.setattr(nscale_api, "list_security_groups", _return([]))
    monkeypatch.setattr(nscale_api, "list_file_storages", _return([]))

    regions_module.sync(
        neo4j_session,
        nscale_clients["region"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )
