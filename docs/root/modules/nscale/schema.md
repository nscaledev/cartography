## Nscale Schema

```mermaid
graph LR
O(Organization) -- RESOURCE --> P(Project)
O -- RESOURCE --> U(User)
O -- RESOURCE --> G(Group)
O -- RESOURCE --> R(Role)
P -- RESOURCE --> A(Allocation)
P -- RESOURCE --> PI(ProjectIdentity)
Rgn(Region) -- RESOURCE --> N(Network)
N -- RESOURCE --> SG(SecurityGroup)
Rgn -- RESOURCE --> FSC(FileStorageClass)
FSC -- RESOURCE --> FS(FileStorage)
Rgn -- RESOURCE --> CI(ComputeImage)
Rgn -- RESOURCE --> F(Flavor)
Rgn -- RESOURCE --> CC(ComputeCluster)
CC(ComputeCluster) -- RESOURCE --> CWP(ComputeWorkloadPool)
CWP -- RESOURCE --> CCM(ComputeClusterMachine)
Rgn -- RESOURCE --> CM(ClusterManager)
CM(ClusterManager) -- RESOURCE --> KC(KubernetesCluster)
KC -- RESOURCE --> KWP(KubernetesWorkloadPool)
KC -- RESOURCE --> VC(VirtualCluster)
Rgn -- RESOURCE --> SC(SlurmCluster)
P(Project) -- RESOURCE --> ENV(Environment)
ENV(Environment) -- RESOURCE --> DS(Dataset)
ENV -- RESOURCE --> J(Job)
ENV -- RESOURCE --> JE(JobExport)
ENV -- RESOURCE --> ME(ModelEndpoint)
ENV -. DEPENDS_ON .-> VC
```

### Key Relationships

- All Nscale nodes include the extra label `NscaleEntity` to enable cross-domain `DEPENDS_ON` relationships.
- `RESOURCE` relationships represent containment (parent → child).
- `DEPENDS_ON` relationships represent cross-domain associations and dependencies.
- `Environment` nodes are synthesized per project and depend on their organization, project, and any associated virtual clusters.

### Node Labels

The module emits labels such as:

- `NscaleOrganization`, `NscaleProject`, `NscaleUser`, `NscaleGroup`, `NscaleRole`
- `NscaleRegion`, `NscaleNetwork`, `NscaleSecurityGroup`, `NscaleFileStorage`, `NscaleFileStorageClass`
- `NscaleComputeCluster`, `NscaleComputeWorkloadPool`, `NscaleComputeClusterMachine`
- `NscaleClusterManager`, `NscaleKubernetesCluster`, `NscaleKubernetesWorkloadPool`, `NscaleVirtualCluster`
- `NscaleSlurmCluster`
- `NscaleEnvironment`, `NscaleDataset`, `NscaleJob`, `NscaleJobExport`, `NscaleModel`, `NscaleModelEndpoint`
