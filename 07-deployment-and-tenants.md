# 07. Deployment and tenants

The rules for the **product contour**: the cloud-native products that mess.systems builds, runs and sells, how they are deployed across providers, regions and cells, and how tenants are identified. All examples use the fictional company mess.systems and its fictional **product X** (`x`), a simple records application with login, subscription, an admin console, an API with webhooks and payments.

The fictional records product `x` uses `x.example` in deployment fixtures. Reserve `x.mess.systems` for the publishing platform. Its internal shared services retain the product code `platform`.

This part was shaped by an external review of the standard; thanks to the reviewer.

## 1. Two contours

mess.systems has two contours. They share the character rules, the "names never authorize" rule, the catalog-first procedure, the secrets and identity conventions, and the label grammar of [05](05-labels-and-tags.md). They differ in what a name is made of.

| | Corporate contour | Product contour |
|---|---|---|
| What it covers | Internal services, the `corp`, `eng`, `shared` and `ext` planes, employee devices | Products sold to customers, their environments, cells and tenants |
| Rules | [01](01-naming-conventions.md) to [06](06-endpoint-conventions.md), unchanged | This part, on top of the shared rules |
| Logical identity | `<capability>.<domain>.<plane>` | `<service>.<domain>.<product>` |
| Uniqueness of the leftmost code | Capability code unique in the whole company | Service unique within its product |
| Internal DNS, production | env omitted: `git.sdlc.eng.svc.mess.systems` | env always written: `store.records.x.prd.svc.mess.systems` |
| Public DNS | `www.mess.systems`, `<capability>.apps.mess.systems` | `api.<product-domain>`, production only |
| Cost axis | `capability` | `product`, `domain`, `service` |
| SPIFFE trust domain | `mess.systems`, non-prod `<env>.mess.systems` | `product.mess.systems`, `nonprod.product.mess.systems`, `sandbox.product.mess.systems` |

**How they coexist.**

- An object belongs to exactly one contour. The catalog records it as `contour: corp` or `contour: product`.
- A product is already a plane in the corporate contour ([01 section 4.1](01-naming-conventions.md#41-planes): `<product>`). The product contour keeps that: the third label of an internal product name is the product code, and a product code is never one of `shared`, `corp`, `eng`, `ext`.
- Shared services that every product uses (build, registry, product-side observability) are the product **`platform`**, the same code and meaning as the `platform` plane.
- A product uses corporate services (SSO for staff, the forge, the secrets manager) under their corporate names. A corporate service never takes a product-contour name.
- The asymmetry in environments is deliberate: the corporate contour keeps its short production names; the product contour writes `prd` so that every name parses the same way in every environment.

In this standard "contour" means only `corp` or `product` (key `contour`). The data boundary of one customer organisation that has its own instance of a product is called the **organization boundary** and never goes into a name: inside mess.systems it is a dedicated cell `d<tenant-key>` ([tenants](#5-tenants)), and an instance on the customer's side is named by the customer's own standard.

## 2. Product, domain, service, implementation

| Concept | Meaning | Product X example |
|---|---|---|
| `product` | What a customer buys | `x` |
| `domain` | Bounded area inside the product | `records`, `access`, `billing`, `integration`, `admin` |
| `service` | Stable logical service; outlives its implementation | `store`, `export`, `login`, `session`, `subscription`, `payment`, `webhook`, `console` |
| `component` | Conditional: separate deployables of one service | `api`, `worker`, `migrate` |
| `implementation` | Replaceable technology; inventory, never in a name | `postgresql`, `keycloak` |

- A service code is unique **within its product**, not across the company. `x` and another product may both have `login`.
- A domain code may reuse a corporate domain code only with the same meaning (`iam` means identity in both contours). Otherwise it is product-local.
- The implementation is metadata (`implementation` key), never a DNS label, a SPIFFE path segment or an OTel service name. Replacing PostgreSQL does not rename `store`.

Product X, full service list:

| Domain | Services |
|---|---|
| `records` | `store`, `export` |
| `access` | `login`, `session` |
| `billing` | `subscription`, `payment` |
| `integration` | `webhook` |
| `admin` | `console` |

## 3. Environments and DNS

| Env | Code | Contour |
|---|---|---|
| production | `prd` | both |
| staging | `stg` | both |
| test | `tst` | both |
| development | `dev` | both |
| sandbox | `sbx` | product only: short-lived, no customer data, own trust domain |

Internal names in the product contour:

```
<service>[-<component>].<domain>.<product>.<env>.svc.mess.systems            # product-wide
<service>[-<component>].<domain>.<cell>.<product>.<env>.svc.mess.systems     # cell-bound
```

- `store.records.x.prd.svc.mess.systems`, `store.records.c01.x.prd.svc.mess.systems`, `login.access.x.stg.svc.mess.systems`.
- `prd` is always written. The corporate rule "env omitted in prod" ([01 section 3.1](01-naming-conventions.md#31-grammar-a-internal)) is not changed and does not apply here.
- A component that needs its own name adds it to the service label: `store-worker.records.x.prd.svc.mess.systems`.

Public names serve production only and stay clean:

```
api.<product-domain>                 # production
app.<product-domain>, docs.<product-domain>, status.<product-domain>
```

- Non-production environments (`stg`, `tst`, `dev`, `sbx`) have no public name, on `x.mess.systems` or on a separately registered product domain. Staff, CI and tests reach them only by the internal names above, for example `login.access.x.stg.svc.mess.systems`, through the private network.

mess.systems publishes its products in the sub-zone `x.mess.systems` ([grammar B](01-naming-conventions.md#32-grammar-b-public)): the product domain is `<product>.x.mess.systems`. A product with its own registered domain uses that domain instead of the sub-zone, never both.

Use `api.x.mess.systems` only for the showcase and catalog. The model gateway is a product with its own API at `api.model-access.x.mess.systems`. Its internal gateway follows grammar A. Keep service, cell, region, provider and tenant out of public names. In `catalog/products.yaml`, optional `direction`, `projects` and `segments` support portfolio reporting. Reorganising the portfolio must preserve addresses.

A regional API requires an explicit contract, separate registration and a region code distinct from every environment. Validate standalone and customer domains against a verified ownership register. The included web validator covers the brand zone only.

### 3.1 Sign-in and tenants

- Route all products through `https://auth.mess.systems`. This exact issuer must match [OIDC Discovery](https://openid.net/specs/openid-connect-discovery-1_0.html) metadata and the ID token's `iss`. Freeze issuer and RP ID before enrolment. A redirect cannot preserve the [identity pair](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability) (`iss`, `sub`) or transfer passkeys to a new RP ID.
- Use [WebAuthn](https://www.w3.org/TR/webauthn-3/) RP ID `auth.mess.systems` and verify the exact HTTPS origin. Products redirect to sign in. A broader `x.mess.systems` would let sibling product origins request credentials scoped to that parent.
- The closed pilot has no separate stand. It runs on the production customer issuer `https://auth.mess.systems` with RP ID `auth.mess.systems`, and access is limited by invitations or an allow list. Passkeys created during the pilot keep working after the open launch.

Set an expiry for each demo. Use synthetic data, per-host keys and isolated test identities. Demos use no customer issuer. At expiry revoke tokens and certificates, remove DNS and erase data. Untrusted builds run only in disposable isolated CI with no published host, certificate, issuer or live data. Destroy them after the job.

Do not serve untrusted previews on the customer issuer. Open question before external testing: whether to register separate sites for testing and untrusted content.
- Each platform and product host sets its own `__Host-` session cookie with `Secure`, `HttpOnly`, `Path=/` and no `Domain`. Establish local sessions via OIDC. Require CSRF tokens and validate origins on state-changing browser requests. SameSite alone cannot isolate sibling hosts.
- For B2B, register the organisation as a tenant. Home realm discovery maps a verified email domain to its configured IdP (Keycloak, Okta or Microsoft Entra ID). For ambiguous domains ask for the organisation. Verify membership after authentication. Domain selection grants no access. Clients keep the platform issuer.
- Assign individuals an opaque account ID without a fictitious organisation. Keep segments and regions out of hostnames. Decide on dedicated hosting, keys and issuer from law, contracts and operational independence, including for B2G. Select the permitted deployment before collecting email. Do not fail over into a prohibited region.

## 4. Deployment keys

| Key | Meaning | Values | In names |
|---|---|---|---|
| `provider` | Where it runs | catalog codes; own infrastructure and private cloud is the value `own`; public providers get neutral codes (`pub-a`, `pub-b`) | never |
| `jurisdiction` | Legal area whose rules apply | opaque catalog codes (`jur-a`, `jur-b`) | never |
| `region` | Company region code, mapped in the catalog to provider-native regions | `reg-a1`, `reg-b1` | never |
| `site` | Physical or provider location ([01 section 4.4](01-naming-conventions.md#44-environments-and-sites)) | `dc1`, `cld` | never in product-contour names |
| `cell` | Independently deployable copy of the product serving a set of tenants | pooled `c01` to `c99`; dedicated `d<tenant-key>` | yes, the only deployment key in names |
| `tenant-scope` | How tenants share the cell | `pooled`, `dedicated` | never |

**Provider independence.**

- No name contains a provider. A cell moves from `own` to `pub-a` without renaming a service.
- Provider-specific resources (accounts, projects, resource groups, buckets) are rendered from metadata by the provider's own form and limits; the logical identity stays the same on every provider.
- Each product keeps the ability to run on at least two providers, one of which may be `own`. A design that only works on one provider is recorded as an exception with a review date.
- Provider codes are neutral: a provider's commercial name lives in the catalog, not in codes, names or labels.

## 5. Tenants

A tenant is identified by three opaque keys, from the outside in:

| Key | Who | Form | Example |
|---|---|---|---|
| `tenant-operator` | Party that runs the service for the customer: mess.systems itself or a partner | `op-` plus 6 characters | `op-a7k2mz` |
| `tenant-entity` | Legal entity that holds the contract | `le-` plus 6 characters | `le-q4w9np` |
| `tenant-customer` | End customer organisation that uses the product | `ec-` plus 6 characters | `ec-h3t8rd` |

- The 6 characters use the asset-id alphabet of [06](06-endpoint-conventions.md#2-form): `a-z 2-9` without `o l i`, first character a letter. Keys are allocated by the catalog, opaque and immutable. They never contain a customer name, brand, country or contract number.
- The full tenant path is `op-a7k2mz/le-q4w9np/ec-h3t8rd`. A tenant without a partner has mess.systems as operator.
- Examples and documentation use generic names only ("operator A", "entity B", "customer C").
- **Pooled tenants never appear in names.** They are rows and labels.
- **A dedicated tenant** gets its own cell named `d<key>` after the 6 characters of the key of the legal entity (`tenant-entity`): `dq4w9np`. All end customers of that entity share its dedicated cell. Example: `store.records.dq4w9np.x.prd.svc.mess.systems`.

## 6. What goes into a name

| Goes into names | Stays in metadata only |
|---|---|
| `service`, `domain`, `product`, `env`, `cell` (which includes the dedicated tenant key) | `provider`, `jurisdiction`, `region`, `site`, `tenant-scope`, `residency`, pooled tenant keys, `implementation`, `owner`, `cost-center`, `criticality`, `data-class` |

## 7. Governance labels

Labels follow the grammar of [05](05-labels-and-tags.md). Each key has a class:

- **required**: the author sets it; a resource without it fails the check.
- **conditional**: required when its condition holds.
- **derived**: filled by tooling from the catalog or the pipeline; never typed by hand.

| Key | Class | Values | Note |
|---|---|---|---|
| `contour` | required | `corp`, `product` | |
| `product`, `domain`, `service` | required (product contour) | catalog codes | cost axis of the product contour |
| `component` | conditional: the service has more than one deployable | `api`, `worker`, `migrate` | |
| `env` | required | `prd`, `stg`, `tst`, `dev`, `sbx` | |
| `owner` | required | group ID | as in 05 |
| `cost-center` | required | `cc-<name>` | as in 05 |
| `criticality` | required (product contour) | `critical`, `high`, `medium`, `low` | |
| `data-class` | required | `public`, `internal`, `confidential`, `restricted` | as in 05 |
| `residency` | required (product contour) | jurisdiction code, or `any` | required even when `any` |
| `tenant-scope` | required (product contour runtime) | `pooled`, `dedicated` | |
| `cell` | conditional: cell-bound resource | `c01`, `d<key>` | |
| `tenant-operator`, `tenant-entity`, `tenant-customer` | conditional: dedicated resource | `op-…`, `le-…`, `ec-…` | |
| `lifecycle` | conditional: not an ordinary long-lived resource | `ephemeral`, `retiring` | absent means active |
| `provider`, `region`, `jurisdiction`, `site` | derived | from the cell in the catalog | |
| `managed-by` | derived | `opentofu`, `argo-cd`, `ansible` | set by the IaC module or GitOps tool |
| `source-repo` | derived | `<org>/<repo>` | set by CI |
| `implementation` | derived | install code | from the catalog |

**Reconciliation with 05.** The cost tags of [05 section 2](05-labels-and-tags.md#2-cost-tags-finops) stay as they are for the corporate contour. In the product contour the required cost tags are `cost-center`, `owner`, `env`, `product`, `domain`, `service`; `capability` is not set. `initiative` and `plane` remain optional in both contours.

## 8. OpenTelemetry

| Attribute | Product contour | Product X example |
|---|---|---|
| `service.namespace` | `<product>.<domain>` | `x.records` |
| `service.name` | `<service>`, or `<service>-<component>` | `store`, `store-worker` |
| `deployment.environment.name` | env code | `prd` |
| `service.instance.id` | generated per instance | |
| `service.version` | release version | |

Cell, tenant scope and provider are resource attributes with the `mess.systems.` prefix (`mess.systems.cell`), not part of the service name. The corporate contour keeps the application form of [01 section 5](01-naming-conventions.md#5-object-forms).

## 9. SPIFFE

The product contour has three trust domains, separate from the corporate `mess.systems`:

| Trust domain | Environments |
|---|---|
| `spiffe://product.mess.systems` | `prd` |
| `spiffe://nonprod.product.mess.systems` | `stg`, `tst`, `dev` |
| `spiffe://sandbox.product.mess.systems` | `sbx` |

Path: `/<product>/<domain>/<service>[/<cell>]`, with the env as the first segment in the non-prod and sandbox domains: `spiffe://product.mess.systems/x/records/store/c01`, `spiffe://nonprod.product.mess.systems/stg/x/access/login`. Crossing trust domains needs explicit federation; a non-prod workload never holds a production identity.

## 10. Executable standard

The vocabulary and the rules of this part are also data in the repository:

| Path | Content |
|---|---|
| `schema/resource-metadata.schema.json` | JSON Schema for the metadata of a product-contour resource |
| `catalog/*.yaml` | Vocabulary: contours, environments, providers, jurisdictions, regions, cells, environment classes and reserved spellings, product X domains and services, label classes, sites, public DNS exceptions |
| `tests/golden/*.yaml` | Golden examples: metadata and the names it must produce, including the one object, one env code check |
| `tests/check_golden.py` | Test that validates the golden examples against the schema and the catalog |
| `tests/names/*.yaml` | Name examples, valid and invalid, for the forms of the corporate contour and the operations objects |
| `tests/check_names.py` | Test that checks the name examples and the site and DNS exception registers |

CI runs the test on every pull request. The data files are examples for the fictional product X; an organisation replaces the catalog with its own.

## 11. Refusals (reject the name if…)

| Smell | Rule broken |
|---|---|
| provider, region, jurisdiction or site in a product-contour name | [Deployment keys](#4-deployment-keys) |
| pooled tenant key, customer name or brand in any name | [Tenants](#5-tenants) |
| implementation (`postgresql`, `keycloak`) as a service code | [Product, domain, service, implementation](#2-product-domain-service-implementation) |
| product-contour internal name without env | [Environments and DNS](#3-environments-and-dns) |
| cell, internal domain or any environment in a public name | [Environments and DNS](#3-environments-and-dns) |
| product code equal to `shared`, `corp`, `eng` or `ext` | [Two contours](#1-two-contours) |
| production and non-production workloads in one trust domain | [SPIFFE](#9-spiffe) |
| resource without `residency` in the product contour | [Governance labels](#7-governance-labels) |
| real provider name as a provider code | [Deployment keys](#4-deployment-keys) |
| class code on a resource that serves one env | [Environment class](#121-environment-class) |
| environment alias in any name | [DNS alias of an env](#122-dns-alias-of-an-env) |
| cluster named `-prd` that runs non-production pools | [Clusters and node pools](#123-clusters-and-node-pools) |
| two different env codes in the names of one object | [One object, one env code](#1210-one-object-one-env-code) |
| external token without `owner`, `consumer` or `expires` | [Access tokens](#129-access-tokens-issued-by-external-systems) |

## 12. Infrastructure objects of a product (v2.5)

Rules for the objects a product needs around its services: environment classes, clusters, images, hosts, buckets, infrastructure as code and access tokens. They apply to the product contour only; the corporate contour ([01](01-naming-conventions.md) to [06](06-endpoint-conventions.md)) is unchanged and may adopt them later by its own decision.

### 12.1 Environment class

Some resources serve several environments at once: a cloud project, a node pool, a database cluster that holds the `stg` and `tst` databases. They carry an environment class instead of an env code.

| Class | Envs | Trust domain |
|---|---|---|
| `prd` | `prd` | `product.mess.systems` |
| `nonprod` | `stg`, `tst`, `dev` | `nonprod.product.mess.systems` |
| `sandbox` | `sbx` | `sandbox.product.mess.systems` |

- The class is recorded in `catalog/environments.yaml` (key `class`).
- A class code goes into a name only when the resource really serves more than one env: `x-nonprod` (cloud project), `x-records-store-nonprod` (database cluster). Objects inside it still write their own env: database `x_records_store_stg`.
- A resource that serves one env never uses the class code.

### 12.2 DNS alias of an env

Use the codes in `catalog/environments.yaml` everywhere. The spellings `stage` and `test` are reserved and rejected in every name. No environment code appears in public DNS ([environments and DNS](#3-environments-and-dns)).

### 12.3 Clusters and node pools

| Object | Form | Example |
|---|---|---|
| Cluster for one env or class | `<product>-k8s-<env-or-class>` | `x-k8s-prd`, `x-k8s-nonprod` |
| Cluster that runs several classes | `<product>-k8s-multi` | `x-k8s-multi` |
| Node pool | `<cluster>-<env-or-class>` | `x-k8s-multi-prd`, `x-k8s-multi-nonprod` |
| Namespace of a product env | `<product>-<env>` | `x-prd`, `x-stg` |

A cluster name never claims an env it does not exclusively run: a cluster with a `nonprod` pool is not called `-prd`.

### 12.4 Product platform and corporate services

A service lives in the product `platform` when the product cannot run in its own deployment without it: the identity provider for customers and product operators, the product mesh, the product secrets store, CI runners and registry of the product, product-side observability. The corporate contour keeps what serves staff and engineering of the whole company. If one installation serves both, it keeps its corporate name and the product refers to it.

| Service | Contour | Name |
|---|---|---|
| IdP of product X operators | product | `login.access.platform.prd.svc.mess.systems` |
| Customer IdP | product | `customer-login.access.platform.prd.svc.mess.systems` |
| Mesh coordinator for product cells | product | `mesh.net.platform.prd.svc.mess.systems` |
| Staff SSO | corp | `sso.iam.shared.svc.mess.systems` (unchanged) |

### 12.5 Container images and registry

| Object | Form | Example |
|---|---|---|
| Image | `<registry>/<product>/<service>[-<component>]:<tag>` | `<registry>/x/store-worker:v1.4.0` |
| Release tag | `vX.Y.Z`, immutable | `v1.4.0` |
| Build tag | `main-<sha7>`, optional `pr-<n>` | `main-3f9c2d1` |

The registry host belongs to the vendor or the platform, not to the name; manifests keep it in one variable (`image.registry`). Commit hash and build number are annotations, not labels.

### 12.6 Hosts that carry several roles

Host form stays `<site>-<plane-or-product>-<domain>-<service>-<env>-<NN>`. When one host carries several roles, it is named after its main role; the other roles are listed in metadata `roles`. Renaming is not needed when roles move off the host.

### 12.7 Infrastructure as code and runners

- New service `iac` in domain `build` of product `platform`: state storage and plan/apply pipelines.
- A CI runner is a component of `ci`, not a separate service: `ci-runner.build.platform.prd.svc.mess.systems`.

| Object | Form | Example |
|---|---|---|
| Stack directory | `stacks/<product-or-platform>/<env-or-class>` | `stacks/x/prd`, `stacks/platform/prd` |
| Bootstrap stack | `bootstrap` (applied by hand once) | `bootstrap` |
| Module | `modules/<capability>` | `modules/k8s`, `modules/pg` |
| State key | `<product-or-platform>/<stack>/<env>.tfstate` | `x/app/prd.tfstate`, `bootstrap/platform/prd.tfstate` |
| Resource address | `<service>_<env>` (snake_case) | `x_k8s_prd` |

The repositories that hold this code are named by the [object forms](01-naming-conventions.md#5-object-forms) of the naming conventions: `<product>-<domain>-iac`, for example `platform-build-iac`. Git branches, CI workflows and jobs follow [operations objects](08-operations-objects.md).

### 12.8 Buckets

| Object | Form | Example |
|---|---|---|
| Bucket | `<product>-<domain>-<service>-<env-or-class>` | `platform-build-iac-prd`, `x-records-backup-prd` |
| Bucket, provider with global names | `<org>-` + the above | `<org>-platform-build-iac-prd` |

Whether `<org>-` is used is decided once per provider and recorded in the catalog (`catalog/deployment.yaml`, key `global_bucket_names`).

### 12.9 Access tokens issued by external systems

Personal access tokens, API keys of SaaS services and forge tokens are named:

```
<issuer>-<consumer>-<scope>-<access>
```

| Part | Meaning | Examples |
|---|---|---|
| `issuer` | organisation or system that issued the token | `forge-x`, `mirror` |
| `consumer` | who uses it: agent, service, runner | `agent`, `gitops`, `ci-runner` |
| `scope` | what it acts on: repository, project, service | `infra`, `registry` |
| `access` | level | `ro`, `rw`, `adm` |

Example: `forge-x-agent-infra-rw`. Required metadata: `owner`, `consumer`, `expires` (ISO 8601). Where the token has a description field, write the metadata there; otherwise in the custom metadata of the secret that stores it. A token without `expires` is not issued; a non-expiring token needs a catalog entry. The value lives only in the secrets store ([03](03-secrets-conventions.md)).

### 12.10 One object, one env code

All names of one object use the same environment code. Include public DNS in the check of `names`.
