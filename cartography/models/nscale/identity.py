from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeSchema, ExtraNodeLabels
from cartography.models.core.relationships import OtherRelationships, make_target_node_matcher
from cartography.models.nscale.base import NscaleDependsOnRel, NscaleNodeProperties, NscaleParentRel

NSCALE_EXTRA_LABELS: ExtraNodeLabels = ExtraNodeLabels(["NscaleEntity"])

@dataclass(frozen=True)
class NscaleOrganizationSchema(CartographyNodeSchema):
    label: str = "NscaleOrganization"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships([NscaleDependsOnRel()])
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleProjectSchema(CartographyNodeSchema):
    label: str = "NscaleProject"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleUserSchema(CartographyNodeSchema):
    label: str = "NscaleUser"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleGroupSchema(CartographyNodeSchema):
    label: str = "NscaleGroup"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleRoleSchema(CartographyNodeSchema):
    label: str = "NscaleRole"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleServiceAccountSchema(CartographyNodeSchema):
    label: str = "NscaleServiceAccount"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleOAuth2ProviderSchema(CartographyNodeSchema):
    label: str = "NscaleOAuth2Provider"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleQuotaSchema(CartographyNodeSchema):
    label: str = "NscaleQuota"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleACLSchema(CartographyNodeSchema):
    label: str = "NscaleACL"
    properties: NscaleNodeProperties = NscaleNodeProperties()
    other_relationships: OtherRelationships = OtherRelationships(
        [
            NscaleParentRel(
                _target_node_label="NscaleOrganization",
                _target_node_matcher=make_target_node_matcher({"id": PropertyRef("parent_id")}),
            ),
            NscaleDependsOnRel(),
        ],
    )
    extra_node_labels: ExtraNodeLabels = NSCALE_EXTRA_LABELS

@dataclass(frozen=True)
class NscaleAllocationSchema(CartographyNodeSchema):
    label: str = "NscaleAllocation"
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
class NscaleProjectIdentitySchema(CartographyNodeSchema):
    label: str = "NscaleProjectIdentity"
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
