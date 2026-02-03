import logging
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.identity import NscaleIdentityContext
from cartography.intel.nscale import transform_regions
from cartography.intel.nscale.util import build_nscale_id, list_or_none
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.regions_and_networking import (
    NscaleComputeImageSchema,
    NscaleFileStorageClassSchema,
    NscaleFileStorageSchema,
    NscaleFlavorSchema,
    NscaleNetworkSchema,
    NscaleRegionSchema,
    NscaleSecurityGroupSchema,
)
from cartography.util import timeit

logger = logging.getLogger(__name__)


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
    region_client: NscaleClient,
    context: NscaleIdentityContext,
    update_tag: int,
    common_job_parameters: dict[str, Any],
) -> None:
    logger.info("Starting Nscale regions sync")

    regions: list[dict[str, Any]] = []
    networks: list[dict[str, Any]] = []
    security_groups: list[dict[str, Any]] = []
    storage_classes: list[dict[str, Any]] = []
    storages: list[dict[str, Any]] = []
    compute_images: list[dict[str, Any]] = []
    flavors: list[dict[str, Any]] = []

    for org_id in context.organization_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue
        regions_raw = list_or_none("regions", api.list_regions, region_client, org_id)
        if regions_raw:
            regions.extend(transform_regions.transform_regions(org_node_id, regions_raw))

        storage_classes_raw = list_or_none(
            "file storage classes",
            api.list_file_storage_classes,
            region_client,
            org_id,
        )
        if storage_classes_raw:
            storage_classes.extend(
                transform_regions.transform_file_storage_classes(storage_classes_raw),
            )

        compute_images_raw = list_or_none(
            "compute images",
            api.list_compute_images,
            region_client,
            org_id,
        )
        if compute_images_raw:
            compute_images.extend(
                transform_regions.transform_compute_images(org_node_id, compute_images_raw),
            )

        flavors_raw = list_or_none("flavors", api.list_flavors, region_client, org_id)
        if flavors_raw:
            flavors.extend(transform_regions.transform_flavors(flavors_raw))

    for org_id, project_id in context.project_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        project_node_id = build_nscale_id("Project", project_id)
        if org_node_id is None or project_node_id is None:
            continue

        networks_raw = list_or_none(
            "networks",
            api.list_networks,
            region_client,
            org_id,
            project_id,
        )
        if networks_raw:
            networks.extend(
                transform_regions.transform_networks(
                    org_node_id,
                    project_node_id,
                    networks_raw,
                ),
            )

        security_groups_raw = list_or_none(
            "security groups",
            api.list_security_groups,
            region_client,
            org_id,
            project_id,
        )
        if security_groups_raw:
            security_groups.extend(
                transform_regions.transform_security_groups(
                    org_node_id,
                    project_node_id,
                    security_groups_raw,
                ),
            )

        storages_raw = list_or_none(
            "file storages",
            api.list_file_storages,
            region_client,
            org_id,
            project_id,
        )
        if storages_raw:
            storages.extend(
                transform_regions.transform_file_storages(
                    org_node_id,
                    project_node_id,
                    storages_raw,
                ),
            )

    _load_nodes(neo4j_session, NscaleRegionSchema(), regions, update_tag)
    _load_nodes(neo4j_session, NscaleNetworkSchema(), networks, update_tag)
    _load_nodes(neo4j_session, NscaleSecurityGroupSchema(), security_groups, update_tag)
    _load_nodes(neo4j_session, NscaleFileStorageClassSchema(), storage_classes, update_tag)
    _load_nodes(neo4j_session, NscaleFileStorageSchema(), storages, update_tag)
    _load_nodes(neo4j_session, NscaleComputeImageSchema(), compute_images, update_tag)
    _load_nodes(neo4j_session, NscaleFlavorSchema(), flavors, update_tag)

    for schema in (
        NscaleRegionSchema(),
        NscaleNetworkSchema(),
        NscaleSecurityGroupSchema(),
        NscaleFileStorageClassSchema(),
        NscaleFileStorageSchema(),
        NscaleComputeImageSchema(),
        NscaleFlavorSchema(),
    ):
        GraphJob.from_node_schema(schema, common_job_parameters).run(neo4j_session)

    logger.info("Completed Nscale regions sync")
