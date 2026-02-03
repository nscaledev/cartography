COMPUTE_CLUSTERS = [
    {
        "id": "cluster-1",
        "name": "compute-cluster",
        "region_id": "region-1",
        "network_id": "net-1",
    },
]

COMPUTE_WORKLOAD_POOLS = [
    {
        "id": "pool-1",
        "name": "pool-a",
        "flavor_id": "flavor-1",
        "image_id": "img-1",
        "security_group_id": "sg-1",
    },
]

COMPUTE_CLUSTER_MACHINES = [
    {
        "id": "machine-1",
        "name": "node-1",
        "flavor_id": "flavor-1",
        "image_id": "img-1",
    },
]
