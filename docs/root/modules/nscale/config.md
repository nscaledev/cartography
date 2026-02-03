## Nscale Configuration

Follow these steps to sync Nscale resources with Cartography.

1. Prepare an Nscale access token.
1. Export the token in an environment variable (for example `NSCALE_TOKEN`).
1. Run Cartography and pass the token environment variable name with `--nscale-token-env-var` if it differs from `NSCALE_TOKEN`.

### Optional configuration

- `NSCALE_ORG_IDS`: Comma-separated fallback list of organization IDs if organization discovery is unavailable.
- Base URL overrides:
  - `NSCALE_IDENTITY_HOST`
  - `NSCALE_REGION_HOST`
  - `NSCALE_COMPUTE_HOST`
  - `NSCALE_KUBERNETES_HOST`
  - `NSCALE_SLURM_HOST`
  - `NSCALE_FINE_TUNING_BASE_URL`
  - `NSCALE_INFERENCE_BASE_URL`

### Example

```bash
export NSCALE_TOKEN=...secret...
cartography --neo4j-uri bolt://localhost:7687 --nscale-token-env-var NSCALE_TOKEN
```
