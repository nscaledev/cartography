import cartography.intel.nscale.regions as regions_module
from cartography.intel.nscale import api as nscale_api
import tests.data.nscale.regions as regions_data
from tests.integration.util import check_nodes, check_rels


def _return(value):
    return lambda *args, **kwargs: value


def test_nscale_regions_sync_loads_nodes_and_relationships(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
):
    monkeypatch.setattr(nscale_api, "list_regions", _return(regions_data.REGIONS))
    monkeypatch.setattr(
        nscale_api,
        "list_file_storage_classes",
        _return(regions_data.FILE_STORAGE_CLASSES),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_compute_images",
        _return(regions_data.COMPUTE_IMAGES),
    )
    monkeypatch.setattr(nscale_api, "list_flavors", _return(regions_data.FLAVORS))
    monkeypatch.setattr(nscale_api, "list_networks", _return(regions_data.NETWORKS))
    monkeypatch.setattr(
        nscale_api,
        "list_security_groups",
        _return(regions_data.SECURITY_GROUPS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_file_storages",
        _return(regions_data.FILE_STORAGES),
    )

    regions_module.sync(
        neo4j_session,
        nscale_clients["region"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )

    assert check_nodes(
        neo4j_session,
        "NscaleRegion",
        ["resource_id", "name"],
    ) == {("region-1", "eu-west")}

    assert check_nodes(
        neo4j_session,
        "NscaleNetwork",
        ["resource_id", "name"],
    ) == {("net-1", "primary")}

    assert check_nodes(
        neo4j_session,
        "NscaleSecurityGroup",
        ["resource_id", "name"],
    ) == {("sg-1", "default")}

    assert check_nodes(
        neo4j_session,
        "NscaleFileStorageClass",
        ["resource_id", "name"],
    ) == {("fsc-1", "standard")}

    assert check_nodes(
        neo4j_session,
        "NscaleFileStorage",
        ["resource_id", "name"],
    ) == {("fs-1", "fs-data")}

    assert check_nodes(
        neo4j_session,
        "NscaleComputeImage",
        ["resource_id", "name"],
    ) == {("img-1", "ubuntu-22")}

    assert check_nodes(
        neo4j_session,
        "NscaleFlavor",
        ["resource_id", "name"],
    ) == {("flavor-1", "gpu-small")}

    # RESOURCE relationships
    assert check_rels(
        neo4j_session,
        "NscaleNetwork",
        "resource_id",
        "NscaleRegion",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("net-1", "region-1")}

    assert check_rels(
        neo4j_session,
        "NscaleSecurityGroup",
        "resource_id",
        "NscaleNetwork",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("sg-1", "net-1")}

    # DEPENDS_ON relationships
    assert check_rels(
        neo4j_session,
        "NscaleRegion",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("region-1", "org-1")}

    assert check_rels(
        neo4j_session,
        "NscaleNetwork",
        "resource_id",
        "NscaleProjectIdentity",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("net-1", "proj-ident-1")}
