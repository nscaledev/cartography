from __future__ import annotations

from typing import Any

from cartography.intel.nscale.util import build_nscale_id, build_node_payload, get_first


def transform_regions(
    org_node_id: str,
    regions_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    regions: list[dict[str, Any]] = []
    for region in regions_raw:
        payload = build_node_payload(
            "Region",
            region,
            parent_id=None,
            depends_on_ids=[org_node_id],
        )
        if payload:
            regions.append(payload)
    return regions


def transform_file_storage_classes(
    storage_classes_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    storage_classes: list[dict[str, Any]] = []
    for storage_class in storage_classes_raw:
        region_id = get_first(storage_class, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        payload = build_node_payload(
            "FileStorageClass",
            storage_class,
            parent_id=parent_id,
            depends_on_ids=[parent_id],
        )
        if payload:
            storage_classes.append(payload)
    return storage_classes


def transform_compute_images(
    org_node_id: str,
    images_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    compute_images: list[dict[str, Any]] = []
    for image in images_raw:
        region_id = get_first(image, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        payload = build_node_payload(
            "ComputeImage",
            image,
            parent_id=parent_id,
            depends_on_ids=[org_node_id, parent_id],
        )
        if payload:
            compute_images.append(payload)
    return compute_images


def transform_flavors(
    flavors_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    flavors: list[dict[str, Any]] = []
    for flavor in flavors_raw:
        region_id = get_first(flavor, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        payload = build_node_payload(
            "Flavor",
            flavor,
            parent_id=parent_id,
            depends_on_ids=[parent_id],
        )
        if payload:
            flavors.append(payload)
    return flavors


def transform_networks(
    org_node_id: str,
    project_node_id: str,
    networks_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    networks: list[dict[str, Any]] = []
    for network in networks_raw:
        region_id = get_first(network, ["region_id", "regionId"])
        parent_id = build_nscale_id("Region", region_id) if region_id else None
        project_identity_id = get_first(network, ["project_identity_id", "identity_id", "identityId"])
        depends_on = [org_node_id, project_node_id, parent_id]
        if project_identity_id:
            depends_on.append(build_nscale_id("ProjectIdentity", project_identity_id))
        payload = build_node_payload(
            "Network",
            network,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            networks.append(payload)
    return networks


def transform_security_groups(
    org_node_id: str,
    project_node_id: str,
    groups_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    security_groups: list[dict[str, Any]] = []
    for group in groups_raw:
        network_id = get_first(group, ["network_id", "networkId"])
        parent_id = build_nscale_id("Network", network_id) if network_id else None
        region_id = get_first(group, ["region_id", "regionId"])
        project_identity_id = get_first(group, ["project_identity_id", "identity_id", "identityId"])
        depends_on = [org_node_id, project_node_id, parent_id]
        if region_id:
            depends_on.append(build_nscale_id("Region", region_id))
        if project_identity_id:
            depends_on.append(build_nscale_id("ProjectIdentity", project_identity_id))
        payload = build_node_payload(
            "SecurityGroup",
            group,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            security_groups.append(payload)
    return security_groups


def transform_file_storages(
    org_node_id: str,
    project_node_id: str,
    storages_raw: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    storages: list[dict[str, Any]] = []
    for storage in storages_raw:
        storage_class_id = get_first(
            storage,
            ["class_id", "storage_class_id", "file_storage_class_id"],
        )
        parent_id = build_nscale_id("FileStorageClass", storage_class_id) if storage_class_id else None
        region_id = get_first(storage, ["region_id", "regionId"])
        network_id = get_first(storage, ["network_id", "networkId"])
        depends_on = [
            org_node_id,
            project_node_id,
            parent_id,
            build_nscale_id("Region", region_id) if region_id else None,
            build_nscale_id("Network", network_id) if network_id else None,
        ]
        payload = build_node_payload(
            "FileStorage",
            storage,
            parent_id=parent_id,
            depends_on_ids=depends_on,
        )
        if payload:
            storages.append(payload)
    return storages
