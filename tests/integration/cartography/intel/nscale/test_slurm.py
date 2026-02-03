import cartography.intel.nscale.slurm as slurm_module
from cartography.intel.nscale import api as nscale_api
import tests.data.nscale.slurm as slurm_data
from tests.integration.util import check_nodes, check_rels


def _return(value):
    return lambda *args, **kwargs: value


def test_nscale_slurm_sync_loads_nodes_and_relationships(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
    nscale_regions_loaded,
):
    monkeypatch.setattr(
        nscale_api,
        "list_slurm_clusters",
        _return(slurm_data.SLURM_CLUSTERS),
    )

    slurm_module.sync(
        neo4j_session,
        nscale_clients["slurm"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )

    assert check_nodes(
        neo4j_session,
        "NscaleSlurmCluster",
        ["resource_id", "name"],
    ) == {("slurm-1", "slurm-cluster")}

    assert check_rels(
        neo4j_session,
        "NscaleSlurmCluster",
        "resource_id",
        "NscaleRegion",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("slurm-1", "region-1")}

    assert check_rels(
        neo4j_session,
        "NscaleSlurmCluster",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("slurm-1", "org-1")}

    assert check_rels(
        neo4j_session,
        "NscaleSlurmCluster",
        "resource_id",
        "NscaleProject",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("slurm-1", "proj-1")}
