from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeSchema, ExtraNodeLabels
from cartography.models.core.relationships import OtherRelationships, make_target_node_matcher
from cartography.models.nscale.base import NscaleDependsOnRel, NscaleNodeProperties, NscaleParentRel

NSCALE_EXTRA_LABELS: ExtraNodeLabels = ExtraNodeLabels(["NscaleEntity"])

@dataclass(frozen=True)
class NscaleRegionSchema(CartographyNodeSchema):
    label: str = "NscaleRegion"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships([NscaleDependsOnRel()])
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleNetworkSchema(CartographyNodeSchema):
    label: str = "NscaleNetwork"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleRegion",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleSecurityGroupSchema(CartographyNodeSchema):
    label: str = "NscaleSecurityGroup"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleNetwork",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleFileStorageClassSchema(CartographyNodeSchema):
    label: str = "NscaleFileStorageClass"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleRegion",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleFileStorageSchema(CartographyNodeSchema):
    label: str = "NscaleFileStorage"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleFileStorageClass",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleComputeImageSchema(CartographyNodeSchema):
    label: str = "NscaleComputeImage"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleRegion",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleFlavorSchema(CartographyNodeSchema):
    label: str = "NscaleFlavor"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleRegion",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS
