**English** | [Русский](README.ru.md) | [简体中文](README.zh-CN.md)

# mess.systems naming standard

The naming standard of **mess.systems**: one grammar for DNS names, hosts, repositories, images, buckets, databases, Kubernetes objects, observability, secrets paths, and identities (humans, admins, service accounts, AI agents, workloads).

It is a living template: it is applied, questioned, and revised as understanding grows. Use it as-is or adapt it to your own organisation.

**Status:** v2.7, evolving. Names and rules may still change; changes are recorded in the changelog below.

## Why

Names are the cheapest architecture decision and the most expensive one to change. When every team names things its own way, you get product names in DNS, access rules hidden in hostnames, secrets organised by vendor, and service accounts indistinguishable from AI agents. This standard derives every name from the same few axes, taken in order: **plane, domain, capability, product, env**. As a result, a name can be predicted from intake data and reviewed mechanically.

## Files

| File | What it fixes |
|---|---|
| [01-naming-conventions.md](01-naming-conventions.md) | Character rules, the ten metadata keys, DNS grammars, codes, object forms (hosts, repos, images, buckets, k8s, observability), TLS, procedure, refusals |
| [02-worked-example.md](02-worked-example.md) | A fictional organisation migrating legacy names (`grafana.corp.lan`, `vm042`, `secret/users/...`) to the standard |
| [03-secrets-conventions.md](03-secrets-conventions.md) | Secrets manager (OpenBao / HashiCorp Vault) mounts, paths, items and fields, policies, auth roles, metadata |
| [04-identity-conventions.md](04-identity-conventions.md) | Humans, admins, break-glass, service accounts, agents, groups and tiers, SPIFFE, mesh groups, k8s RBAC, DB roles, gateway clients |
| [05-labels-and-tags.md](05-labels-and-tags.md) | Key/value labels and tags: cost tags, CI runner labels, Kubernetes labels and annotations, cloud tags, issue and PR labels, platform limits |
| [06-endpoint-conventions.md](06-endpoint-conventions.md) | Employee devices: name form, profiles and forms, metadata, the `endpoint` capability code, DNS, BYOD, PAW, refusals |
| [07-deployment-and-tenants.md](07-deployment-and-tenants.md) | Product contour: product, domain, service, implementation; environments and DNS; deployment keys, cells, tenants, governance labels, OpenTelemetry, SPIFFE |
| [08-operations-objects.md](08-operations-objects.md) | Operations objects: Git branches and tags, CI and scheduled jobs, backups and snapshots, hypervisor guests, API gateways, DNS records, PostgreSQL objects |
| [schema/](schema/), [catalog/](catalog/), [tests/](tests/) | Executable standard: JSON Schema, example vocabulary, site and public DNS exception registers, golden and name examples checked in CI |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose changes and discussion rules |
| [i18n/](i18n/) | Russian and Simplified Chinese translations (informative) |
| [LICENSE](LICENSE) | CC BY 4.0 |

Start with the [naming procedure](01-naming-conventions.md#9-naming-procedure) and the [worked encodings](01-naming-conventions.md#11-worked-encodings), then read the [worked example](02-worked-example.md).

## Core ideas in one screen

- **Two DNS grammars.** A names internal capabilities. B reserves `auth.mess.systems` for sign-in and `api.x.mess.systems` for the showcase. Each product owns its API, for example `api.model-access.x.mess.systems`. See [public names](01-naming-conventions.md).

- Staff connect via `vpn.mess.systems` and then start at the internal tiles portal `intranet.collab.corp.svc.mess.systems`. Inside NetBird staff can also use `https://go.svc.mess.systems/help`. Staff requests go to `help@mess.systems`. Customers use `support@mess.systems`.
- **One install, one name.** Aliases are time-boxed redirects.
- **Names carry no authorization.** Labels route and identify; access comes from groups and policies (least privilege, [NIST SP 800-53 AC-6](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-06)).
- **Same ten metadata keys everywhere** (`plane, domain, capability, product, env, owner, tier, scope, data_class, exposure`). DNS encodes four; catalogs, secrets metadata, k8s labels, and hypervisor tags carry the rest.
- **Identity kind is visible in the ID.** Agents are not service accounts: they act autonomously, need an accountable human operator, and get their own prefix and secrets node.
- **Secrets live with their consumer**, one mount per plane, path `<domain>/<capability>/<env>/<item>`, policy per consumer identity.
- **Three group prefixes**: `tier-`, `role-`, `app-`.
- **The trust domain is not the DNS zone** ([SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/)).
- **Lowercase, digits, hyphen** in every external identifier; `snake_case` only where the system forbids hyphens.
- **Product-agnostic.** Products named in examples (IdP, secrets manager, mesh VPN, git forge, registry, dashboards…) are interchangeable illustrations, not requirements.

`mess.systems` is the organisation's own domain and appears in the examples; replace it with yours when adapting.

## Design rationale

The standard is checked against the DNS constraints of [RFC 1035](https://www.rfc-editor.org/rfc/rfc1035), [RFC 1123](https://www.rfc-editor.org/rfc/rfc1123), and [RFC 9499](https://www.rfc-editor.org/rfc/rfc9499), and against common enterprise practice: [Microsoft Cloud Adoption Framework resource naming](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming), [OpenBao](https://openbao.org/docs/concepts/policies/) and [Vault](https://developer.hashicorp.com/vault/docs/concepts/policies) policy and path guidance, the [SPIFFE ID specification](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md), [Kubernetes object names](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/), and the [NIST SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) controls [AC-2](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-02) (account management) and [AC-6](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-06) (least privilege).

Questioned and kept:

| Question | Decision | Why |
|---|---|---|
| Six labels in prod (`sso.iam.shared.svc.mess.systems`) too deep? | Keep | RFC 1035 allows 63 characters per label and 253 per name. Per-name ACME certificates make wildcard depth matter only for endpoints that cannot use ACME. Depth buys a derivable name |
| `svc` collides with Kubernetes `svc.cluster.local`? | Keep `svc` | Different suffix, different resolver (see [grammar A](01-naming-conventions.md#31-grammar-a-internal)) |
| Private pseudo-TLD (`.lan`, `.corp`, `.internal`)? | No, use a subdomain of a registered domain | [ICANN reserved `.internal` for private use](https://www.icann.org/en/board-activities-and-meetings/materials/approved-resolutions-special-meeting-of-the-icann-board-29-07-2024-en#section2.a) (Board resolution 2024.07.29.06), so the old objection that it is unreserved no longer holds. The choice stays: a subdomain of the registered domain has publicly verifiable ownership, cannot collide with another organisation's names, and follows [Microsoft guidance](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/selecting-the-forest-root-domain) and the reasons behind [RFC 8375](https://www.rfc-editor.org/rfc/rfc8375) and [RFC 6761](https://www.rfc-editor.org/rfc/rfc6761). `.local` is reserved for mDNS ([RFC 6762](https://www.rfc-editor.org/rfc/rfc6762)), so never use it |
| Env omitted in prod DNS but present on hosts/schemas? | Keep | DNS is zone-shortened; inventories are not |
| One shared LLM gateway keeps one name (`gateway.ai.corp`) even when products use it? | Keep | One install, one name; `gateway.ai.platform` is reserved, not minted |

## Changelog

### v2.7 (current)

This version also contains the changes prepared as v2.6, which was not released separately.

- Public DNS serves production only: non-production environments have no public name and are reached by their internal names under `svc.mess.systems` ([grammar B](01-naming-conventions.md#32-grammar-b-public), [environments and DNS](07-deployment-and-tenants.md#3-environments-and-dns)). The list of names allowed in public DNS is written in grammar B.
- Split-horizon: public DNS answers `NXDOMAIN` for `svc.mess.systems` and `mgmt.mess.systems` and every name below them; internally these are two zones without further delegation; internal certificates come only from the internal CA ([grammar A](01-naming-conventions.md#31-grammar-a-internal)).
- `go.svc.mess.systems` uses only the internal CA; the public ACME alternative is removed ([staff links](04-identity-conventions.md#43-mesh-dns)).
- The employee tiles portal is internal only, at `intranet.collab.corp.svc.mess.systems`; `work.mess.systems` is no longer public. `vpn.mess.systems` is the only public exception in `catalog/dns-exceptions.yaml` ([mesh DNS](04-identity-conventions.md#43-mesh-dns)).
- The demo portal has no public name: `demo.apps.mess.systems` is removed, and the `apps.mess.systems` portal form leaves grammar B. The demo uses `demo.gov.ext.svc.mess.systems` ([grammar B](01-naming-conventions.md#32-grammar-b-public)).
- The rationale for not using `.internal` is updated for the ICANN reservation ([design rationale](#design-rationale)).
- [PR #9](https://github.com/mess-systems/naming-standard/pull/9): platform X surfaces reserved, product APIs scoped to their products, customer and staff entry points aligned, private HTTPS staff links.

- [Hyphen parse rule](01-naming-conventions.md#11-hyphen-parse-rule): plane and domain codes are one token, a name is parsed by position, and qualifiers live in labels, not in names.
- Infrastructure-as-code repositories are named `<plane>-<domain>-iac` or `<product>-<domain>-iac`, with no tool or site in the name and one plane and domain per repository ([object forms](01-naming-conventions.md#5-object-forms)).
- Two public sub-zones of the brand: `apps.mess.systems` and `x.mess.systems` for products (the showcase); public names outside the grammars only through the register `catalog/dns-exceptions.yaml` ([grammar B: public](01-naming-conventions.md#32-grammar-b-public)).
- Site codes are registered in `catalog/sites.yaml`, with no city, address or provider ([environments and sites](01-naming-conventions.md#44-environments-and-sites)).
- Mounts, roles and issuers of the database, ssh and pki engines ([engines other than kv](03-secrets-conventions.md#21-engines-other-than-kv)).
- Product access groups `app-<product>-<access>` ([product access groups](04-identity-conventions.md#34-product-access-groups)); mesh group `router-<site>`; names of mesh policies, rules, posture checks, networks, resources, setup keys and nameserver groups ([mesh VPN groups](04-identity-conventions.md#4-mesh-vpn-groups)).
- IdP realms, OIDC clients of agents and of humans' tools, token audiences and the actor of a token exchange ([IdP objects](04-identity-conventions.md#6-idp-objects)).
- [Temporary database users](04-identity-conventions.md#111-temporary-database-users): `v_<auth>_<identity>_<role>_<ts>_<rand6>`, at most 63 characters, never truncated as a whole.
- Product contour: products published in `x.mess.systems`, the note on the fictional product X, and the term "organization boundary" ([deployment and tenants](07-deployment-and-tenants.md)).
- New part [operations objects](08-operations-objects.md).
- The worked encoding of the mesh coordinator uses NetBird (`shared-net-netbird`).
- Executable standard: `catalog/sites.yaml`, `catalog/dns-exceptions.yaml`, `tests/names/` and `tests/check_names.py`, checked in CI.

### v2.5

- Product contour, new [section 12](07-deployment-and-tenants.md#12-infrastructure-objects-of-a-product-v25) on infrastructure objects. The corporate contour (parts 01 to 06) is unchanged.
- Shared resources use `prd`, `nonprod` or `sandbox`. Individual environments always use short codes.
- Forms for clusters and node pools (`<product>-k8s-<env-or-class>`, `-multi`), container images and tags, hosts with several roles (metadata `roles`), IaC stacks and state keys, buckets with an optional `<org>-` prefix for providers with global names.
- Boundary rule between product `platform` and corporate services; new platform service `iac`, CI runner as component `runner` of `ci`.
- Naming and required metadata (`owner`, `consumer`, `expires`) for access tokens issued by external systems.
- Executable standard: catalog keys `class`, `reserved_alias`, `global_bucket_names`; schema fields `names`, `roles`; golden test "one object, one env code".

### v2.4

- Added a second contour. The **corporate contour** (internal services, devices; parts 01 to 06) is unchanged. The new **product contour** for cloud-native products is described in [deployment and tenants](07-deployment-and-tenants.md): product, domain, service and implementation as separate concepts; service unique within its product; shared platform services as product `platform`.
- Deployment keys `provider` (own infrastructure is the value `own`), `jurisdiction`, `region`, `site`, `cell`, `tenant-scope`; only `cell` (and a dedicated tenant key) goes into names. Tenants identified by three opaque keys (operator, legal entity, end customer). `residency` is a required label.
- Product contour writes `prd` in internal DNS; public customer names stay `api.<product-domain>` and `api.stg.<product-domain>`. New env code `sbx` (product contour only).
- Governance labels classified as required, conditional or derived, reconciled with [labels and tags](05-labels-and-tags.md).
- OpenTelemetry mapping (`service.namespace` = `<product>.<domain>`) and separate SPIFFE trust domains for prod, non-prod and sandbox.
- Executable standard: `schema/`, `catalog/`, `tests/golden/` and a CI check.
- Shaped by an external review of the standard.

### v2.3

- New domain `device` (employee devices, device-side agents, virtual desktops); the capability `endpoint` moves there from `infra`. The tech radar and software catalog already use `device` as a category, so one code serves both.
- New capability codes: `vdi` (server-side virtual workplace, domain `device`) and `assistant` (AI assistant chat, domain `ai`).

### v2.2

- Added [endpoint conventions](06-endpoint-conventions.md): employee laptops and desktops are named `<profile>-<form>-<asset-id>` (profiles `std`, `eng`, `paw`; forms `lt`, `dt`; 6-character opaque asset ID), with no service DNS records, BYOD handling and PAW as a device class, not a tier.
- New capability code `endpoint` (device-side) in the `infra` row.
- SPIFFE node example for a workstation is now `node/std-lt-a1b2c3`, never a user handle.

### v2.1

- Added [labels and tags](05-labels-and-tags.md): one key/value grammar, required cost tags (`cost-center`, `owner`, `env`, `capability`), CI runner labels with purpose, isolation and a `default` runner visible to every organization, Kubernetes labels and annotations, cloud tags, issue and PR labels as `prefix/value`.
- Cloud and hypervisor tags are native key/value tags; `<key>-<value>` only where the platform has none.
- `data_class` is written `data-class` in tags.

### v2

- Multi-word codes are hyphenated (`data-catalog`, `hub-cache`, `service-desk`), never concatenated.
- Capability codes are unique across **all** domains (e.g. the document database is `docstore`, not `docs`; LLM tracing is `llm-traces`, not `traces`; the AI guardrail is `guard`, not `policy`).
- The public `apps.<brand>` zone is defined as the `ext` zone under grammar B.
- Host form gains a leading site code: `<site>-<plane>-<domain>-<product>-<env>-<NN>`.
- Added [secrets](03-secrets-conventions.md) and [identity](04-identity-conventions.md) conventions; one metadata label set applied everywhere.
- SPIFFE trust domain is the organisation (`spiffe://mess.systems`), path `/<plane>/<domain>/<capability>`.
- Explicit rule: a DNS label is never an authorization input.

### v1

- Capability-first internal grammar, shallow public grammar, plane as the first isolation axis, one install with one URL, providers as catalog IDs.

## Open questions

- A generic cutover runbook (order for DNS, secrets mounts, SPIFFE trust domain). The [cutover order](02-worked-example.md#8-cutover-order) in the worked example sketches one.
- Whether `obs` stays a separate domain or folds into `infra`.
- cloud.ru Evolution tag limits are not yet confirmed in public docs; [labels and tags](05-labels-and-tags.md) uses the Tag Management Service limits until then.

## Discussing and contributing

- **Questions, ideas, "how would you name X?"**: start a thread in [GitHub Discussions](https://github.com/mess-systems/naming-standard/discussions).
- **Concrete change proposals** (new code, rule change, bug in an example): open an [issue](https://github.com/mess-systems/naming-standard/issues) with the *Proposal* template, then a pull request.
- Read [CONTRIBUTING.md](CONTRIBUTING.md) first, especially the publication checklist: never post real internal hostnames, IPs, secrets, or personal data in issues, discussions, or examples.

## Translations

- English is the normative text; on any discrepancy, the English version prevails.
- Translations live in `i18n/<lang>/` under the same filenames: Russian in `i18n/ru/`, Simplified Chinese in `i18n/zh-CN/`. Translated READMEs are `README.ru.md` and `README.zh-CN.md` in the repository root.
- Only explanations are translated. Names, tokens, codes, FQDNs, paths, and code blocks are identical in every language.
- Each translation records in its header the English source commit it matches. To update one, follow the *Translations* section of [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Text licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE) ([license deed](https://creativecommons.org/licenses/by/4.0/)). You may share and adapt it, including commercially, with attribution: "mess.systems naming standard (https://github.com/mess-systems/naming-standard), CC BY 4.0".
