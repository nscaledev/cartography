from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeSchema, ExtraNodeLabels
from cartography.models.core.relationships import OtherRelationships, make_target_node_matcher
from cartography.models.nscale.base import NscaleDependsOnRel, NscaleNodeProperties, NscaleParentRel

NSCALE_EXTRA_LABELS: ExtraNodeLabels = ExtraNodeLabels(["NscaleEntity"])

@dataclass(frozen=True)
class NscaleComputeClusterSchema(CartographyNodeSchema):
    label: str = "NscaleComputeCluster"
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
class NscaleComputeWorkloadPoolSchema(CartographyNodeSchema):
    label: str = "NscaleComputeWorkloadPool"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleComputeCluster",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleComputeClusterMachineSchema(CartographyNodeSchema):
    label: str = "NscaleComputeClusterMachine"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleComputeWorkloadPool",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS
