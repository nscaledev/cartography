REGIONS = [
    {"id": "region-1", "name": "eu-west"},
]

NETWORKS = [
    {
        "id": "net-1",
        "name": "primary",
        "region_id": "region-1",
        "project_identity_id": "proj-ident-1",
    },
]

SECURITY_GROUPS = [
    {
        "id": "sg-1",
        "name": "default",
        "network_id": "net-1",
        "region_id": "region-1",
        "project_identity_id": "proj-ident-1",
    },
]

FILE_STORAGE_CLASSES = [
    {
        "id": "fsc-1",
        "name": "standard",
        "region_id": "region-1",
    },
]

FILE_STORAGES = [
    {
        "id": "fs-1",
        "name": "fs-data",
        "class_id": "fsc-1",
        "region_id": "region-1",
        "network_id": "net-1",
    },
]

COMPUTE_IMAGES = [
    {
        "id": "img-1",
        "name": "ubuntu-22",
        "region_id": "region-1",
    },
]

FLAVORS = [
    {
        "id": "flavor-1",
        "name": "gpu-small",
        "region_id": "region-1",
    },
]
