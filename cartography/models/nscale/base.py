from dataclasses import dataclass

from cartography.models.core.common import PropertyRef
from cartography.models.core.nodes import CartographyNodeProperties
from cartography.models.core.relationships import (
    CartographyRelProperties,
    CartographyRelSchema,
    LinkDirection,
    TargetNodeMatcher,
    make_target_node_matcher,
)


@dataclass(frozen=True)
class NscaleNodeProperties(CartographyNodeProperties):
    id: PropertyRef = PropertyRef("id")
    resource_id: PropertyRef = PropertyRef("resource_id")
    name: PropertyRef = PropertyRef("name")
    lastupdated: PropertyRef = PropertyRef("lastupdated", set_in_kwargs=True)


@dataclass(frozen=True)
class NscaleRelProperties(CartographyRelProperties):
    lastupdated: PropertyRef = PropertyRef("lastupdated", set_in_kwargs=True)


@dataclass(frozen=True)
class NscaleParentRel(CartographyRelSchema):
    _target_node_label: str
    _target_node_matcher: TargetNodeMatcher
    direction: LinkDirection = LinkDirection.INWARD
    rel_label: str = "RESOURCE"
    properties: NscaleRelProperties = NscaleRelProperties()

    @property
    def target_node_label(self) -> str:
        return self._target_node_label

    @property
    def target_node_matcher(self) -> TargetNodeMatcher:
        return self._target_node_matcher


@dataclass(frozen=True)
class NscaleDependsOnRel(CartographyRelSchema):
    target_node_label: str = "NscaleEntity"
    target_node_matcher: TargetNodeMatcher = make_target_node_matcher(
        {"id": PropertyRef("depends_on_ids", one_to_many=True)},
    )
    direction: LinkDirection = LinkDirection.OUTWARD
    rel_label: str = "DEPENDS_ON"
    properties: NscaleRelProperties = NscaleRelProperties()
