import logging
from dataclasses import dataclass
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale import transform_identity
from cartography.intel.nscale.util import (
    build_nscale_id,
    build_node_payload,
    list_or_none,
)
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.identity import (
    NscaleACLSchema,
    NscaleAllocationSchema,
    NscaleOAuth2ProviderSchema,
    NscaleOrganizationSchema,
    NscaleProjectIdentitySchema,
    NscaleProjectSchema,
    NscaleQuotaSchema,
    NscaleRoleSchema,
    NscaleGroupSchema,
    NscaleServiceAccountSchema,
    NscaleUserSchema,
)
from cartography.util import timeit

logger = logging.getLogger(__name__)


@dataclass
class NscaleIdentityContext:
    organization_ids: list[str]
    project_ids: list[tuple[str, str]]


def _load_nodes(
    neo4j_session: neo4j.Session,
    schema: CartographyNodeSchema,
    data: list[dict[str, Any]],
    update_tag: int,
) -> None:
    if not data:
        return
    load(neo4j_session, schema, data, lastupdated=update_tag)




@timeit
def sync(
    neo4j_session: neo4j.Session,
    identity_client: NscaleClient,
    region_client: NscaleClient,
    update_tag: int,
    common_job_parameters: dict[str, Any],
    organization_ids: list[str] | None = None,
    project_ids_override: list[tuple[str, str]] | None = None,
) -> NscaleIdentityContext:
    logger.info("Starting Nscale identity sync")

    organizations_raw: list[dict[str, Any]] = []
    if organization_ids:
        for org_id in organization_ids:
            try:
                organizations_raw.append(api.get_organization(identity_client, org_id))
            except Exception:
                organizations_raw.append({"id": org_id})
    else:
        organizations_raw = api.list_organizations(identity_client)
    organizations, org_ids = transform_identity.transform_organizations(organizations_raw)

    _load_nodes(neo4j_session, NscaleOrganizationSchema(), organizations, update_tag)

    projects: list[dict[str, Any]] = []
    users: list[dict[str, Any]] = []
    groups: list[dict[str, Any]] = []
    roles: list[dict[str, Any]] = []
    service_accounts: list[dict[str, Any]] = []
    oauth2_providers: list[dict[str, Any]] = []
    quotas: list[dict[str, Any]] = []
    acls: list[dict[str, Any]] = []
    allocations: list[dict[str, Any]] = []
    project_identities: list[dict[str, Any]] = []

    project_ids: list[tuple[str, str]] = []
    project_ids_seen: set[tuple[str, str]] = set()

    for org_id in org_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue
        projects_raw = list_or_none("projects", api.list_projects, identity_client, org_id)
        if projects_raw:
            projects_payloads, new_project_ids = transform_identity.transform_projects(
                org_id,
                org_node_id,
                projects_raw,
            )
            projects.extend(projects_payloads)
            for key in new_project_ids:
                project_ids.append(key)
                project_ids_seen.add(key)

        users_raw = list_or_none("users", api.list_users, identity_client, org_id)
        if users_raw:
            users.extend(transform_identity.transform_users(org_node_id, users_raw))
        groups_raw = list_or_none("groups", api.list_groups, identity_client, org_id)
        if groups_raw:
            groups.extend(transform_identity.transform_groups(org_node_id, groups_raw))
        roles_raw = list_or_none("roles", api.list_roles, identity_client, org_id)
        if roles_raw:
            roles.extend(transform_identity.transform_roles(org_node_id, roles_raw))
        service_accounts_raw = list_or_none(
            "service accounts",
            api.list_service_accounts,
            identity_client,
            org_id,
        )
        if service_accounts_raw:
            service_accounts.extend(
                transform_identity.transform_service_accounts(
                    org_node_id,
                    service_accounts_raw,
                ),
            )
        oauth2_providers_raw = list_or_none(
            "oauth2 providers",
            api.list_oauth2_providers,
            identity_client,
            org_id,
        )
        if oauth2_providers_raw:
            oauth2_providers.extend(
                transform_identity.transform_oauth2_providers(
                    org_node_id,
                    oauth2_providers_raw,
                ),
            )
        quotas_raw = list_or_none("quotas", api.list_quotas, identity_client, org_id)
        if quotas_raw:
            quotas.extend(transform_identity.transform_quotas(org_node_id, quotas_raw))
        acls_raw = list_or_none("acls", api.list_acls, identity_client, org_id)
        if acls_raw:
            acls.extend(transform_identity.transform_acls(org_node_id, acls_raw))

    if project_ids_override:
        for org_id, project_id in project_ids_override:
            if not org_id or not project_id:
                continue
            key = (org_id, project_id)
            if key in project_ids_seen:
                continue
            org_node_id = build_nscale_id("Organization", org_id)
            if org_node_id is None:
                continue
            project_node_id = build_nscale_id("Project", project_id)
            if project_node_id is None:
                continue
            payload = build_node_payload(
                "Project",
                {"id": project_id},
                parent_id=org_node_id,
                depends_on_ids=[org_node_id],
            )
            if payload:
                projects.append(payload)
                project_ids.append(key)
                project_ids_seen.add(key)

    for org_id, project_id in project_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        project_node_id = build_nscale_id("Project", project_id)
        if org_node_id is None or project_node_id is None:
            continue

        project_identities.extend(
            transform_identity.transform_project_identities(
                org_node_id,
                project_node_id,
                list_or_none(
                    "project identities",
                    api.list_project_identities,
                    identity_client,
                    org_id,
                    project_id,
                )
                or [],
            ),
        )

    for org_id in org_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue
        allocations.extend(
            transform_identity.transform_allocations(
                org_node_id,
                list_or_none("allocations", api.list_allocations, identity_client, org_id)
                or [],
            ),
        )

    _load_nodes(neo4j_session, NscaleProjectSchema(), projects, update_tag)
    _load_nodes(neo4j_session, NscaleUserSchema(), users, update_tag)
    _load_nodes(neo4j_session, NscaleGroupSchema(), groups, update_tag)
    _load_nodes(neo4j_session, NscaleRoleSchema(), roles, update_tag)
    _load_nodes(neo4j_session, NscaleServiceAccountSchema(), service_accounts, update_tag)
    _load_nodes(neo4j_session, NscaleOAuth2ProviderSchema(), oauth2_providers, update_tag)
    _load_nodes(neo4j_session, NscaleQuotaSchema(), quotas, update_tag)
    _load_nodes(neo4j_session, NscaleACLSchema(), acls, update_tag)
    _load_nodes(neo4j_session, NscaleAllocationSchema(), allocations, update_tag)
    _load_nodes(neo4j_session, NscaleProjectIdentitySchema(), project_identities, update_tag)

    for schema in (
        NscaleOrganizationSchema(),
        NscaleProjectSchema(),
        NscaleUserSchema(),
        NscaleGroupSchema(),
        NscaleRoleSchema(),
        NscaleServiceAccountSchema(),
        NscaleOAuth2ProviderSchema(),
        NscaleQuotaSchema(),
        NscaleACLSchema(),
        NscaleAllocationSchema(),
        NscaleProjectIdentitySchema(),
    ):
        GraphJob.from_node_schema(schema, common_job_parameters).run(neo4j_session)

    logger.info("Completed Nscale identity sync")
    return NscaleIdentityContext(organization_ids=org_ids, project_ids=project_ids)
