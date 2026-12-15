# Codebook taxonomy

Tier, Domain and Family are shared classifications. A grouping is one combination of the three. Each label supplies one primary grouping. A metric can occur in several groupings.

```mermaid
flowchart TB
    T[Tier] --> G["Shared grouping"]
    D[Domain] --> G
    F[Family] --> G
    G --> L[Label]
    G --> M[Metric]
    D --> SL["Label secondary level 1"]
    SL --> L
    S1["Metric secondary family 1"] --> M
    S2["Metric secondary family 2"] --> M
    L -. scored relationship .-> M
```

| Classification | Source | Assignment |
|---|---|---|
| Tier, Domain, Family | Label tier, primary domain and family | One combination per label. Metrics take the distinct combinations of all their scored labels and any explicitly reviewed assignments. |
| Label secondary level 1 | Label subdomain | One per label, scoped to its primary domain. |
| Metric secondary family 1 | Framework metric family | Optional. The Composite Trustworthiness Index has no framework family. |
| Metric secondary family 2 | Site metric domain | One per metric. |

The two metric secondary families are independent. A label's optional secondary domain is a separate source field. The catalog view retains metrics awaiting a reviewed grouping. The matrix counts each metric once per cell, even when several labels or tiers place it there.
