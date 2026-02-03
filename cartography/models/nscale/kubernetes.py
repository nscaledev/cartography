from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeSchema, ExtraNodeLabels
from cartography.models.core.relationships import OtherRelationships, make_target_node_matcher
from cartography.models.nscale.base import NscaleDependsOnRel, NscaleNodeProperties, NscaleParentRel

NSCALE_EXTRA_LABELS: ExtraNodeLabels = ExtraNodeLabels(["NscaleEntity"])

@dataclass(frozen=True)
class NscaleClusterManagerSchema(CartographyNodeSchema):
    label: str = "NscaleClusterManager"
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
class NscaleKubernetesClusterSchema(CartographyNodeSchema):
    label: str = "NscaleKubernetesCluster"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleClusterManager",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleKubernetesWorkloadPoolSchema(CartographyNodeSchema):
    label: str = "NscaleKubernetesWorkloadPool"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleKubernetesCluster",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleVirtualClusterSchema(CartographyNodeSchema):
    label: str = "NscaleVirtualCluster"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleKubernetesCluster",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS
