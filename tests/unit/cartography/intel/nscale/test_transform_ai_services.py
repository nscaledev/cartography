from cartography.intel.nscale import transform_ai_services


def test_transform_environments_includes_virtual_clusters():
    virtual_clusters_by_project = {
        "proj-1": ["nscale://kubernetes/virtual-cluster/vcluster-1"],
    }
    environments, env_by_project, default_env_id = transform_ai_services.transform_environments(
        ["org-1"],
        [("org-1", "proj-1")],
        virtual_clusters_by_project,
    )

    assert default_env_id == environments[0]["id"]
    env = env_by_project["proj-1"]
    assert env["resource_id"] == "default-proj-1"
    assert env["depends_on_ids"] == [
        "nscale://identity/organization/org-1",
        "nscale://identity/project/proj-1",
        "nscale://kubernetes/virtual-cluster/vcluster-1",
    ]
