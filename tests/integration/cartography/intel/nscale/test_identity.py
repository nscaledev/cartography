from tests.integration.util import check_nodes, check_rels


def test_nscale_identity_sync_loads_nodes_and_relationships(
    neo4j_session,
    nscale_identity_context,
):
    # Nodes
    assert check_nodes(
        neo4j_session,
        "NscaleOrganization",
        ["resource_id", "name"],
    ) == {("org-1", "My Org")}

    assert check_nodes(
        neo4j_session,
        "NscaleProject",
        ["resource_id", "name"],
    ) == {("proj-1", "Project One")}

    assert check_nodes(
        neo4j_session,
        "NscaleUser",
        ["resource_id", "name"],
    ) == {("user-1", "Alice")}

    assert check_nodes(
        neo4j_session,
        "NscaleGroup",
        ["resource_id", "name"],
    ) == {("group-1", "Platform")}

    assert check_nodes(
        neo4j_session,
        "NscaleRole",
        ["resource_id", "name"],
    ) == {("role-1", "Owner")}

    assert check_nodes(
        neo4j_session,
        "NscaleServiceAccount",
        ["resource_id", "name"],
    ) == {("sa-1", "svc-ci")}

    assert check_nodes(
        neo4j_session,
        "NscaleOAuth2Provider",
        ["resource_id", "name"],
    ) == {("oauth-1", "Google")}

    assert check_nodes(
        neo4j_session,
        "NscaleQuota",
        ["resource_id", "name"],
    ) == {("quota-1", "Default")}

    assert check_nodes(
        neo4j_session,
        "NscaleACL",
        ["resource_id", "name"],
    ) == {("acl-1", "Default ACL")}

    assert check_nodes(
        neo4j_session,
        "NscaleAllocation",
        ["resource_id", "name"],
    ) == {("alloc-1", "Allocation One")}

    assert check_nodes(
        neo4j_session,
        "NscaleProjectIdentity",
        ["resource_id", "name"],
    ) == {("proj-ident-1", "Project Identity")}

    # RESOURCE relationships (parent -> child)
    assert check_rels(
        neo4j_session,
        "NscaleProject",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("proj-1", "org-1")}

    assert check_rels(
        neo4j_session,
        "NscaleAllocation",
        "resource_id",
        "NscaleProject",
        "resource_id",
        "RESOURCE",
        rel_direction_right=False,
    ) == {("alloc-1", "proj-1")}

    # DEPENDS_ON relationships
    assert check_rels(
        neo4j_session,
        "NscaleProject",
        "resource_id",
        "NscaleOrganization",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("proj-1", "org-1")}

    assert check_rels(
        neo4j_session,
        "NscaleACL",
        "resource_id",
        "NscaleProject",
        "resource_id",
        "DEPENDS_ON",
        rel_direction_right=True,
    ) == {("acl-1", "proj-1")}
