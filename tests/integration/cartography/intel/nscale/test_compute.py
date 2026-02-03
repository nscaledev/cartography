import cartography.intel.nscale.compute as compute_module
from cartography.intel.nscale import api as nscale_api
import tests.data.nscale.compute as compute_data
from tests.integration.util import check_nodes, check_rels


def _return(value):
    return lambda *args, **kwargs: value


def test_nscale_compute_sync_loads_nodes_and_relationships(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
    nscale_regions_loaded,
):
    monkeypatch.setattr(
        nscale_api,
        "list_compute_clusters",
        _return(compute_data.COMPUTE_CLUSTERS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_compute_workload_pools",
        _return(compute_data.COMPUTE_WORKLOAD_POOLS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_compute_cluster_machines",
        _return(compute_data.COMPUTE_CLUSTER_MACHINES),
    )

    compute_module.sync(
        neo4j_session,
        nscale_clients["compute"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )

    assert check_nodes(
        neo4j_session,
        "NscaleComputeCluster",
        ["resource_id", "name"],
    ) == {("cluster-1", "compute-cluster")}

    assert check_nodes(
        neo4j_session,
        "NscaleComputeWorkloadPool",
        ["resource_id", "name"],
    ) == {("pool-1", "pool-a")}

    assert check_nodes(
        neo4j_session,
        "NscaleComputeClusterMachine",
        ["resource_id", "name"],
    ) == {("machine-1", "node-1")}

    # RESOURCE relationships
    assert check_rels(
        neo4j_session,
        "NscaleComputeCluster",
        "resource_id",
        "NscaleRegion",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("cluster-1", "region-1")}

    assert check_rels(
        neo4j_session,
        "NscaleComputeWorkloadPool",
        "resource_id",
        "NscaleComputeCluster",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("pool-1", "cluster-1")}

    assert check_rels(
        neo4j_session,
        "NscaleComputeClusterMachine",
        "resource_id",
        "NscaleComputeWorkloadPool",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("machine-1", "pool-1")}

    # DEPENDS_ON relationships
    assert check_rels(
        neo4j_session,
        "NscaleComputeCluster",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("cluster-1", "org-1")}

    assert check_rels(
        neo4j_session,
        "NscaleComputeWorkloadPool",
        "resource_id",
        "NscaleComputeCluster",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("pool-1", "cluster-1")}
