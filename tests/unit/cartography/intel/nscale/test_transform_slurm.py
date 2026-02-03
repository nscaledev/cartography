from cartography.intel.nscale import transform_slurm
from cartography.intel.nscale.util import build_nscale_id


def test_transform_slurm_clusters_uses_metadata_and_spec():
    org_node_id = build_nscale_id("Organization", "org-1")
    clusters_raw = [
        {
            "metadata": {
                "id": "slurm-1",
                "name": "slurm-cluster",
                "projectId": "proj-1",
            },
            "spec": {"regionId": "region-1"},
        }
    ]

    result = transform_slurm.transform_slurm_clusters(org_node_id, clusters_raw)

    assert len(result) == 1
    payload = result[0]
    assert payload["id"] == "nscale://slurm/slurm-cluster/slurm-1"
    assert payload["resource_id"] == "slurm-1"
    assert payload["name"] == "slurm-cluster"
    assert payload["parent_id"] == "nscale://regions/region/region-1"
    assert set(payload["depends_on_ids"]) == {
        "nscale://identity/organization/org-1",
        "nscale://identity/project/proj-1",
        "nscale://regions/region/region-1",
    }
