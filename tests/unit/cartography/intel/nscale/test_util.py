from cartography.intel.nscale import util


def test_build_nscale_id_with_known_entity_type():
    result = util.build_nscale_id("Project", "proj-123")
    assert result == "nscale://identity/project/proj-123"


def test_build_nscale_id_accepts_existing_id():
    existing = "nscale://identity/project/proj-123"
    assert util.build_nscale_id("Project", existing) == existing


def test_build_node_payload_includes_name_and_depends_on():
    payload = util.build_node_payload(
        "Project",
        {"id": "proj-123", "name": "demo"},
        parent_id="nscale://identity/organization/org-1",
        depends_on_ids=["nscale://identity/organization/org-1", None],
    )
    assert payload is not None
    assert payload["id"] == "nscale://identity/project/proj-123"
    assert payload["resource_id"] == "proj-123"
    assert payload["name"] == "demo"
    assert payload["parent_id"] == "nscale://identity/organization/org-1"
    assert payload["depends_on_ids"] == ["nscale://identity/organization/org-1"]


def test_build_node_payload_reads_metadata_fields():
    payload = util.build_node_payload(
        "Project",
        {"metadata": {"id": "proj-999", "name": "metadata-project"}},
        parent_id="nscale://identity/organization/org-1",
    )
    assert payload is not None
    assert payload["id"] == "nscale://identity/project/proj-999"
    assert payload["name"] == "metadata-project"


def test_build_node_payload_returns_none_when_no_id():
    assert util.build_node_payload("Project", {"name": "missing"}) is None
