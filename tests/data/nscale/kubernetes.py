CLUSTER_MANAGERS = [
    {"id": "mgr-1", "name": "manager-one", "region_id": "region-1"},
]

KUBERNETES_CLUSTERS = [
    {
        "id": "k8s-1",
        "name": "cluster-one",
        "manager_id": "mgr-1",
        "region_id": "region-1",
        "flavor_id": "flavor-1",
    },
]

KUBERNETES_WORKLOAD_POOLS = [
    {"id": "kpool-1", "name": "pool-k", "flavor_id": "flavor-1"},
]

VIRTUAL_CLUSTERS = [
    {"id": "vcluster-1", "name": "vcluster-a"},
]
