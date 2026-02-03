import cartography.intel.nscale.ai_services as ai_services_module
import cartography.intel.nscale.kubernetes as kubernetes_module
from cartography.intel.nscale import api as nscale_api
import tests.data.nscale.ai_services as ai_data
import tests.data.nscale.kubernetes as k8s_data
from tests.integration.util import check_nodes, check_rels


def _return(value):
    return lambda *args, **kwargs: value


def test_nscale_ai_services_sync_loads_nodes_and_relationships(
    monkeypatch,
    neo4j_session,
    nscale_clients,
    nscale_common_job_parameters,
    nscale_identity_context,
):
    monkeypatch.setattr(
        nscale_api,
        "list_cluster_managers",
        _return(k8s_data.CLUSTER_MANAGERS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_kubernetes_clusters",
        _return(k8s_data.KUBERNETES_CLUSTERS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_kubernetes_workload_pools",
        _return(k8s_data.KUBERNETES_WORKLOAD_POOLS),
    )
    monkeypatch.setattr(
        nscale_api,
        "list_virtual_clusters",
        _return(k8s_data.VIRTUAL_CLUSTERS),
    )

    virtual_clusters_by_project = kubernetes_module.sync(
        neo4j_session,
        nscale_clients["kubernetes"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
    )

    monkeypatch.setattr(nscale_api, "list_files", _return(ai_data.FILES))
    monkeypatch.setattr(nscale_api, "list_datasets", _return(ai_data.DATASETS))
    monkeypatch.setattr(nscale_api, "list_base_models", _return(ai_data.BASE_MODELS))
    monkeypatch.setattr(nscale_api, "list_jobs", _return(ai_data.JOBS))
    monkeypatch.setattr(nscale_api, "list_job_exports", _return(ai_data.JOB_EXPORTS))
    monkeypatch.setattr(nscale_api, "list_models", _return(ai_data.MODELS))
    monkeypatch.setattr(nscale_api, "list_model_endpoints", _return(ai_data.MODEL_ENDPOINTS))

    ai_services_module.sync(
        neo4j_session,
        nscale_clients["fine_tuning"],
        nscale_clients["inference"],
        nscale_identity_context,
        nscale_common_job_parameters["UPDATE_TAG"],
        nscale_common_job_parameters,
        virtual_clusters_by_project=virtual_clusters_by_project,
    )

    assert check_nodes(
        neo4j_session,
        "NscaleEnvironment",
        ["resource_id", "name"],
    ) == {("default-proj-1", "default")}

    assert check_nodes(
        neo4j_session,
        "NscaleFile",
        ["resource_id", "name"],
    ) == {("file-1", "training.jsonl")}

    assert check_nodes(
        neo4j_session,
        "NscaleDataset",
        ["resource_id", "name"],
    ) == {("dataset-1", "dataset-one")}

    assert check_nodes(
        neo4j_session,
        "NscaleBaseModel",
        ["resource_id", "name"],
    ) == {("base-1", "gpt-base")}

    assert check_nodes(
        neo4j_session,
        "NscaleJob",
        ["resource_id", "name"],
    ) == {("job-1", "finetune")}

    assert check_nodes(
        neo4j_session,
        "NscaleJobExport",
        ["resource_id", "name"],
    ) == {("export-1", "export-one")}

    assert check_nodes(
        neo4j_session,
        "NscaleModel",
        ["resource_id", "name"],
    ) == {("model-1", "finetuned-model")}

    assert check_nodes(
        neo4j_session,
        "NscaleModelEndpoint",
        ["resource_id", "name"],
    ) == {("endpoint-1", "endpoint-one")}

    # RESOURCE relationships
    assert check_rels(
        neo4j_session,
        "NscaleEnvironment",
        "resource_id",
        "NscaleProject",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("default-proj-1", "proj-1")}

    assert check_rels(
        neo4j_session,
        "NscaleDataset",
        "resource_id",
        "NscaleEnvironment",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("dataset-1", "default-proj-1")}

    assert check_rels(
        neo4j_session,
        "NscaleJob",
        "resource_id",
        "NscaleEnvironment",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("job-1", "default-proj-1")}

    assert check_rels(
        neo4j_session,
        "NscaleModelEndpoint",
        "resource_id",
        "NscaleEnvironment",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("endpoint-1", "default-proj-1")}

    # DEPENDS_ON relationships
    assert check_rels(
        neo4j_session,
        "NscaleEnvironment",
        "resource_id",
        "NscaleVirtualCluster",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("default-proj-1", "vcluster-1")}

    assert check_rels(
        neo4j_session,
        "NscaleJob",
        "resource_id",
        "NscaleDataset",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("job-1", "dataset-1")}
