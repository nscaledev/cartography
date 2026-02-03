from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeSchema, ExtraNodeLabels
from cartography.models.core.relationships import OtherRelationships, make_target_node_matcher
from cartography.models.nscale.base import NscaleDependsOnRel, NscaleNodeProperties, NscaleParentRel

NSCALE_EXTRA_LABELS: ExtraNodeLabels = ExtraNodeLabels(["NscaleEntity"])

@dataclass(frozen=True)
class NscaleEnvironmentSchema(CartographyNodeSchema):
    label: str = "NscaleEnvironment"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleProject",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleFileSchema(CartographyNodeSchema):
    label: str = "NscaleFile"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships([NscaleDependsOnRel()])
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleBaseModelSchema(CartographyNodeSchema):
    label: str = "NscaleBaseModel"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships([NscaleDependsOnRel()])
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleModelSchema(CartographyNodeSchema):
    label: str = "NscaleModel"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships([NscaleDependsOnRel()])
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleDatasetSchema(CartographyNodeSchema):
    label: str = "NscaleDataset"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleEnvironment",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleJobSchema(CartographyNodeSchema):
    label: str = "NscaleJob"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleEnvironment",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleJobExportSchema(CartographyNodeSchema):
    label: str = "NscaleJobExport"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleEnvironment",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleModelEndpointSchema(CartographyNodeSchema):
    label: str = "NscaleModelEndpoint"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleEnvironment",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS
