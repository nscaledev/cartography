import logging
from typing import Any

import neo4j

from cartography.client.core.tx import load
from cartography.graph.job import GraphJob
from cartography.intel.nscale import api
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.identity import NscaleIdentityContext
from cartography.intel.nscale import transform_slurm
from cartography.intel.nscale.util import build_nscale_id, list_or_none
from cartography.models.core.nodes import CartographyNodeSchema
from cartography.models.nscale.slurm import NscaleSlurmClusterSchema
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
    slurm_client: NscaleClient,
    context: NscaleIdentityContext,
    update_tag: int,
    common_job_parameters: dict[str, Any],
) -> None:
    logger.info("Starting Nscale slurm sync")

    clusters: list[dict[str, Any]] = []

    for org_id in context.organization_ids:
        org_node_id = build_nscale_id("Organization", org_id)
        if org_node_id is None:
            continue
        clusters_raw = list_or_none(
            "slurm clusters",
            api.list_slurm_clusters,
            slurm_client,
            org_id,
        )
        if clusters_raw:
            clusters.extend(transform_slurm.transform_slurm_clusters(org_node_id, clusters_raw))

    _load_nodes(neo4j_session, NscaleSlurmClusterSchema(), clusters, update_tag)
    GraphJob.from_node_schema(NscaleSlurmClusterSchema(), common_job_parameters).run(
        neo4j_session,
    )

    logger.info("Completed Nscale slurm sync")
