import cartography.intel.nscale.kubernetes as kubernetes_module
from cartography.intel.nscale import api as nscale_api
import tests.data.nscale.kubernetes as kubernetes_data
from tests.integration.util import check_nodes, check_rels


def _return(value):
    return lambda *args, **kwargs: value


def test_nscale_kubernetes_sync_loads_nodes_and_relationships(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
    nscale_regions_loaded,
):
    monkeypatch.setattr(
        nscale_api,
        "list_cluster_managers",
        _return(kubernetes_data.CLUSTER_MANAGERS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_kubernetes_clusters",
        _return(kubernetes_data.KUBERNETES_CLUSTERS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_kubernetes_workload_pools",
        _return(kubernetes_data.KUBERNETES_WORKLOAD_POOLS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_virtual_clusters",
        _return(kubernetes_data.VIRTUAL_CLUSTERS),
    )

    virtual_clusters_by_project = kubernetes_module.sync(
        neo4j_session,
        nscale_clients["kubernetes"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )

    assert virtual_clusters_by_project == {"proj-1": ["nscale://kubernetes/virtual-cluster/vcluster-1"]}

    assert check_nodes(
        neo4j_session,
        "NscaleClusterManager",
        ["resource_id", "name"],
    ) == {("mgr-1", "manager-one")}

    assert check_nodes(
        neo4j_session,
        "NscaleKubernetesCluster",
        ["resource_id", "name"],
    ) == {("k8s-1", "cluster-one")}

    assert check_nodes(
        neo4j_session,
        "NscaleKubernetesWorkloadPool",
        ["resource_id", "name"],
    ) == {("kpool-1", "pool-k")}

    assert check_nodes(
        neo4j_session,
        "NscaleVirtualCluster",
        ["resource_id", "name"],
    ) == {("vcluster-1", "vcluster-a")}

    # RESOURCE relationships
    assert check_rels(
        neo4j_session,
        "NscaleClusterManager",
        "resource_id",
        "NscaleRegion",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("mgr-1", "region-1")}

    assert check_rels(
        neo4j_session,
        "NscaleKubernetesCluster",
        "resource_id",
        "NscaleClusterManager",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("k8s-1", "mgr-1")}

    assert check_rels(
        neo4j_session,
        "NscaleKubernetesWorkloadPool",
        "resource_id",
        "NscaleKubernetesCluster",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("kpool-1", "k8s-1")}

    assert check_rels(
        neo4j_session,
        "NscaleVirtualCluster",
        "resource_id",
        "NscaleKubernetesCluster",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("vcluster-1", "k8s-1")}

    # DEPENDS_ON relationships
    assert check_rels(
        neo4j_session,
        "NscaleVirtualCluster",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("vcluster-1", "org-1")}
