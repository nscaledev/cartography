from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import build_node_payload, build_nscale_id, get_first, get_list


def transform_organizations(
    organizations_raw: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    organizations: list[dict[str, Any]] = []
    org_ids: list[str] = []
    for org in organizations_raw:
        payload = build_node_payload("Organization", org)
        if payload:
            organizations.append(payload)
            org_ids.append(payload["resource_id"])
    return organizations, org_ids


def transform_projects(
    org_id: str,
    org_node_id: str,
    projects_raw: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[tuple[str, str]]]:
    projects: list[dict[str, Any]] = []
    project_ids: list[tuple[str, str]] = []
    for project in projects_raw:
        payload = build_node_payload(
            "Project",
            project,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            projects.append(payload)
            project_ids.append((org_id, payload["resource_id"]))
    return projects, project_ids


def transform_users(
    org_node_id: str,
    users_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    users: list[dict[str, Any]] = []
    for user in users_raw:
        payload = build_node_payload(
            "User",
            user,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            users.append(payload)
    return users


def transform_groups(
    org_node_id: str,
    groups_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    for group in groups_raw:
        payload = build_node_payload(
            "Group",
            group,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            groups.append(payload)
    return groups


def transform_roles(
    org_node_id: str,
    roles_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    roles: list[dict[str, Any]] = []
    for role in roles_raw:
        payload = build_node_payload(
            "Role",
            role,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            roles.append(payload)
    return roles


def transform_service_accounts(
    org_node_id: str,
    service_accounts_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    service_accounts: list[dict[str, Any]] = []
    for account in service_accounts_raw:
        payload = build_node_payload(
            "ServiceAccount",
            account,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            service_accounts.append(payload)
    return service_accounts


def transform_oauth2_providers(
    org_node_id: str,
    providers_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    providers: list[dict[str, Any]] = []
    for provider in providers_raw:
        payload = build_node_payload(
            "OAuth2Provider",
            provider,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            providers.append(payload)
    return providers


def transform_quotas(
    org_node_id: str,
    quotas_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    quotas: list[dict[str, Any]] = []
    for quota in quotas_raw:
        payload = build_node_payload(
            "Quota",
            quota,
            parent_id=org_node_id,
            depends_on_ids=[org_node_id],
        )
        if payload:
            quotas.append(payload)
    return quotas


def transform_acls(
    org_node_id: str,
    acls_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    acls: list[dict[str, Any]] = []
    for acl in acls_raw:
        depends_on: list[str | None] = [org_node_id]
        for ref in get_list(acl, ["project_id", "projectId"]):
            depends_on.append(build_nscale_id("Project", ref))
        for ref in get_list(acl, ["user_id", "userId", "users"]):
            depends_on.append(build_nscale_id("User", ref))
        for ref in get_list(acl, ["group_id", "groupId", "groups"]):
            depends_on.append(build_nscale_id("Group", ref))
        for ref in get_list(acl, ["role_id", "roleId", "roles"]):
            depends_on.append(build_nscale_id("Role", ref))

        payload = build_node_payload(
            "ACL",
            acl,
            parent_id=org_node_id,
            depends_on_ids=depends_on,
        )
        if payload:
            acls.append(payload)
    return acls


def transform_allocations(
    org_node_id: str,
    allocations_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    allocations: list[dict[str, Any]] = []
    for allocation in allocations_raw:
        project_id = get_first(allocation, ["project_id", "projectId"])
        if project_id is None and isinstance(allocation.get("metadata"), dict):
            project_id = get_first(allocation["metadata"], ["project_id", "projectId"])
        project_node_id = build_nscale_id("Project", project_id) if project_id else None
        payload = build_node_payload(
            "Allocation",
            allocation,
            parent_id=project_node_id,
            depends_on_ids=[org_node_id, project_node_id],
        )
        if payload:
            allocations.append(payload)
    return allocations


def transform_project_identities(
    org_node_id: str,
    project_node_id: str,
    identities_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    project_identities: list[dict[str, Any]] = []
    for identity in identities_raw:
        payload = build_node_payload(
            "ProjectIdentity",
            identity,
            parent_id=project_node_id,
            depends_on_ids=[org_node_id, project_node_id],
        )
        if payload:
            project_identities.append(payload)
    return project_identities
