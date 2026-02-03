import logging
import os

import neo4j

import cartography.intel.nscale.ai_services
import cartography.intel.nscale.compute
import cartography.intel.nscale.identity
import cartography.intel.nscale.kubernetes
import cartography.intel.nscale.regions
import cartography.intel.nscale.slurm
from cartography.config import Config
from cartography.intel.nscale.client import DEFAULT_COMPUTE_HOST
from cartography.intel.nscale.client import DEFAULT_FINE_TUNING_BASE_URL
from cartography.intel.nscale.client import DEFAULT_IDENTITY_HOST
from cartography.intel.nscale.client import DEFAULT_INFERENCE_BASE_URL
from cartography.intel.nscale.client import DEFAULT_KUBERNETES_HOST
from cartography.intel.nscale.client import DEFAULT_REGION_HOST
from cartography.intel.nscale.client import DEFAULT_SLURM_HOST
from cartography.intel.nscale.client import NscaleClient
from cartography.intel.nscale.client import NscaleClientConfig
from cartography.util import timeit

logger = logging.getLogger(__name__)


@timeit
def start_nscale_ingestion(neo4j_session: neo4j.Session, config: Config) -> None:
    if not config.nscale_token:
        logger.info(
            "Nscale import is not configured - skipping this module. "
            "See docs to configure.",
        )
        return

    common_job_parameters = {
        "UPDATE_TAG": config.update_tag,
    }

    identity_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get("NSCALE_IDENTITY_HOST", DEFAULT_IDENTITY_HOST),
            token=config.nscale_token,
        ),
    )
    region_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get("NSCALE_REGION_HOST", DEFAULT_REGION_HOST),
            token=config.nscale_token,
        ),
    )
    compute_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get("NSCALE_COMPUTE_HOST", DEFAULT_COMPUTE_HOST),
            token=config.nscale_token,
        ),
    )
    kubernetes_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get("NSCALE_KUBERNETES_HOST", DEFAULT_KUBERNETES_HOST),
            token=config.nscale_token,
        ),
    )
    slurm_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get("NSCALE_SLURM_HOST", DEFAULT_SLURM_HOST),
            token=config.nscale_token,
        ),
    )
    fine_tuning_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_FINE_TUNING_BASE_URL", DEFAULT_FINE_TUNING_BASE_URL
            ),
            token=config.nscale_token,
        ),
    )
    inference_client = NscaleClient(
        NscaleClientConfig(
            base_url=os.environ.get(
                "NSCALE_INFERENCE_BASE_URL", DEFAULT_INFERENCE_BASE_URL
            ),
            token=config.nscale_token,
        ),
    )

    org_ids: list[str] | None = None
    if not org_ids:
        config_org_ids = getattr(config, "nscale_org_ids", None)
        if config_org_ids:
            org_ids = [
                value.strip() for value in config_org_ids.split(",") if value.strip()
            ]
        else:
            env_org_ids = os.environ.get("NSCALE_ORG_IDS")
            if env_org_ids:
                org_ids = [
                    value.strip() for value in env_org_ids.split(",") if value.strip()
                ]

    identity_context = cartography.intel.nscale.identity.sync(
        neo4j_session,
        identity_client,
        region_client,
        config.update_tag,
        common_job_parameters,
        organization_ids=org_ids,
    )

    cartography.intel.nscale.regions.sync(
        neo4j_session,
        region_client,
        identity_context,
        config.update_tag,
        common_job_parameters,
    )

    cartography.intel.nscale.slurm.sync(
        neo4j_session,
        slurm_client,
        identity_context,
        config.update_tag,
        common_job_parameters,
    )

    cartography.intel.nscale.compute.sync(
        neo4j_session,
        compute_client,
        identity_context,
        config.update_tag,
        common_job_parameters,
    )

    virtual_clusters_by_project = cartography.intel.nscale.kubernetes.sync(
        neo4j_session,
        kubernetes_client,
        identity_context,
        config.update_tag,
        common_job_parameters,
    )

    cartography.intel.nscale.ai_services.sync(
        neo4j_session,
        fine_tuning_client,
        inference_client,
        identity_context,
        config.update_tag,
        common_job_parameters,
        virtual_clusters_by_project=virtual_clusters_by_project,
    )
