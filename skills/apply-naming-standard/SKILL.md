---
name: apply-naming-standard
description: Apply the mess.systems naming standard to a new product or service. Inventory its surfaces, derive names from the standard's rules and catalogs, check them with the repository tests, record gaps in the standard instead of inventing exceptions, and produce a decision table of what a person sees, with every proposal marked as a proposal until a person decides.
---

# Apply the naming standard to a product

Use this skill when a new product, service or platform needs names: public hosts, API, sign-in, account and billing pages, mail senders, support, internal services, staff tooling and environments. The result is a proposal for review. This skill never decides a name and never changes DNS, catalogs or the standard by itself.

The English files in the repository root are normative. Translations in `i18n/` are informative.

## Before you start

1. Read [01 Naming conventions](../../01-naming-conventions.md), especially [character rules](../../01-naming-conventions.md#1-character-rules-apply-to-every-family), [the two DNS grammars](../../01-naming-conventions.md#3-dns-two-grammars-nothing-else), [codes](../../01-naming-conventions.md#4-codes), [the naming procedure](../../01-naming-conventions.md#9-naming-procedure) and [refusals](../../01-naming-conventions.md#10-refusals-reject-the-name-if).
2. Read [07 Deployment and tenants](../../07-deployment-and-tenants.md) for the product contour, environments and [sign-in and tenants](../../07-deployment-and-tenants.md#31-sign-in-and-tenants).
3. Read [04 Identity conventions, mesh DNS and staff links](../../04-identity-conventions.md#43-mesh-dns) and [08 Operations objects, API gateways](../../08-operations-objects.md#5-api-gateways) and [mail and support](../../08-operations-objects.md#61-mail-and-support).
4. Read the catalogs: [`catalog/products.yaml`](../../catalog/products.yaml), [`catalog/public-dns.yaml`](../../catalog/public-dns.yaml), [`catalog/dns-exceptions.yaml`](../../catalog/dns-exceptions.yaml), [`catalog/environments.yaml`](../../catalog/environments.yaml), [`catalog/mail.yaml`](../../catalog/mail.yaml), [`catalog/go.yaml`](../../catalog/go.yaml).
5. Run the repository checks once to confirm the baseline passes:
   ```
   python tests/check_golden.py
   python tests/check_names.py
   ```

## Step 1. Inventory the surfaces

List every place where a person, a client or a machine meets the product. For each surface record who sees it (customer, customer developer, employee, operator, machine) and whether it is public or private. Cover at least:

| Surface | Questions |
|---|---|
| Public web | product page, app, docs, status; on `x.mess.systems` or on a separately registered domain, never both |
| API | public API host, major version in the path, webhooks, `/mcp`, mobile links |
| Auth | customer sign-in, issuer, RP ID, closed pilot access |
| Account and billing | profile, subscription, checkout, payment provider return |
| Mail senders | receipts, news, sign-in mail, notifications; reply mailboxes |
| Support | customer support address and queue; product-specific address only if justified |
| Internal services | product services, gateway behind the API, databases, secrets |
| Staff tooling | operator console, staff entry, short links, staff requests |
| Environments | which of `prd`, `stg`, `tst`, `dev`, `sbx` exist; closed pilot |

Mark surfaces the product does not have as "none". Do not invent surfaces.

## Step 2. Fix the axes and the product code

- Decide the contour of each object: corporate or product ([two contours](../../07-deployment-and-tenants.md#1-two-contours)).
- Propose a product code: lowercase, hyphenated, not a reserved word, not a capability code, not a vendor word, no audience segment (`b2c`, `b2b`, `b2g`, `gov`).
- Check whether the product is already in `catalog/products.yaml`. If not, the code and its `public_domain` are a proposal; do not add them to the catalog without a decision.

## Step 3. Pick names per the rules

Derive each name from the rule that governs its surface, and cite that rule in the table.

- **Public web and API.** [Grammar B](../../01-naming-conventions.md#32-grammar-b-public). Product apex `<product>.x.mess.systems`, surfaces `<surface>.<product>.x.mess.systems` only for surfaces listed for the product. Public DNS serves production only: a non-production environment has no public name and is reached only by its internal name. Each product owns its API; `api.x.mess.systems` is the showcase catalog only. Major version in the path, for example `/v1`.
- **Auth.** One customer issuer and RP ID, `auth.mess.systems`. No product code or segment in the sign-in host, no second sign-in on `x.mess.systems`. The closed pilot runs on the same `auth.mess.systems`, limited by invitations or an allow list, with no separate stand. Separate domains for testing and untrusted content are an open question, not a name to propose as decided.
- **Account and billing.** Inside the product app, `app.<product>.x.mess.systems/account` and `/billing`. `account.x.mess.systems` is reserved and not published. Payment happens on the provider's page.
- **Mail.** Use the streams and reply mailboxes in [`catalog/mail.yaml`](../../catalog/mail.yaml): receipts from `billing@mail.mess.systems` with replies to `billing@mess.systems`, news from `news@updates.mess.systems`.
- **Support.** Customers use `support@mess.systems` with a queue per product. A separate product address only for a separate seller, contractual channel or sale.
- **Internal services.** [Grammar A](../../01-naming-conventions.md#31-grammar-a-internal) and the product-contour form `<service>[-<component>].<domain>.[<cell>.]<product>.<env>.svc.mess.systems`, with `prd` written. A gateway behind a product API is internal and stays out of the public host.
- **Staff tooling.** Staff connect through `vpn.mess.systems` and then start at the internal tiles portal `intranet.collab.corp.svc.mess.systems`, which is reachable only inside the private network. Tiles there are the main path; short links are `https://go.svc.mess.systems/<word>`. Staff requests go to `help@mess.systems` and `service-desk.esm.corp.svc.mess.systems`. Never publish a staff tool under a short public name under the brand.
- **Environments.** Short codes only. Public DNS serves production only; non-production environments use the internal product-contour form with the env code, for example `<service>.<domain>.<product>.stg.svc.mess.systems`. Use only environments the product really has.

## Step 4. Check the names

The repository tests check the examples in `tests/names/` and `tests/golden/`; they have no command-line mode for a single name. To check proposed names:

1. Create a scratch file `tests/names/proposal-<product>.yaml` with one case per proposed name:
   ```yaml
   cases:
     - {kind: public-dns, name: api.<product>.x.mess.systems}
     - {kind: internal-dns, name: <service>.<domain>.<product>.prd.svc.mess.systems}
     - {kind: mailbox, name: support@mess.systems}
   ```
   Kinds include `public-dns`, `internal-dns`, `mailbox`, `mail-dns`, `mail-domain`, `go-link`, `product-code`, `secrets-mount`, `product-secret` and `iac-repo`.
2. Run `python tests/check_names.py`. A line starting with `FAIL` and ending in `refused` means the checker rejects the name; `accepted` means a name marked `invalid: true` passed.
3. Also add names that must be rejected (for example a second sign-in host or a short public staff name) with `invalid: true`, to show the rule holds for this product.
4. Delete the scratch file afterwards unless the reviewer asks to keep the cases.

Limits of the checker: a public name of a product that is not registered in `catalog/products.yaml` is refused, and mail, go-link and internal checks depend on the catalogs. Paths such as `/account` and `/billing` are not checked; review them against the text. A refusal is information, not a reason to add an exception.

## Step 5. Record gaps and defects

When a surface has no name that follows the rules, or the rules, catalogs and tests disagree:

- Do not invent an exception, a new grammar or a new public sub-zone.
- Write a gap entry: the surface, the names considered, the rule or file involved, why it does not fit, and the question for the decision maker.
- Keep the proposal for that surface marked "open".

## Step 6. Produce the decision table

Show what a person sees, one row per surface:

| Surface | Who sees it | Proposed name | Rule | Check | Status |
|---|---|---|---|---|---|
| ... | customer / employee / machine | ... | link to the section | pass / refused / not checked | decided in the standard / proposal / open |

Status rules:

- **decided in the standard**: the exact name is fixed by the standard or a catalog (for example `auth.mess.systems`, `support@mess.systems`).
- **proposal**: derived from the rules for this product, waiting for a decision.
- **open**: a gap from step 5.

Never present a proposal as decided. Do not register DNS, change catalogs, open pull requests or publish anything without an explicit decision on the exact names.

## Worked example: model-access

The B2C model access product, code `model-access`, registered in `catalog/products.yaml` with surfaces `app` and `api`.

| Surface | Who sees it | Name | Rule | Status |
|---|---|---|---|---|
| Product page and app | customer | `model-access.x.mess.systems`, `app.model-access.x.mess.systems` | grammar B | decided in the standard |
| API | customer developer | `https://api.model-access.x.mess.systems/v1` | [API gateways](../../08-operations-objects.md#5-api-gateways) | decided in the standard |
| Sign-in | customer | `auth.mess.systems` (issuer and RP ID) | [sign-in and tenants](../../07-deployment-and-tenants.md#31-sign-in-and-tenants) | decided in the standard |
| Closed pilot sign-in | invited pilot user | `auth.mess.systems`, access by invitation or allow list | sign-in and tenants | decided in the standard |
| Account and billing | customer | `app.model-access.x.mess.systems/account`, `app.model-access.x.mess.systems/billing` | API gateways | decided in the standard |
| Receipts | customer | from `billing@mail.mess.systems`, replies to `billing@mess.systems` | [mail and support](../../08-operations-objects.md#61-mail-and-support) | decided in the standard |
| News | customer | `news@updates.mess.systems` | mail and support | decided in the standard |
| Support | customer | `support@mess.systems`, queue `model-access` | mail and support | decided in the standard |
| Internal completion service | machine | `completion.serving.model-access.prd.svc.mess.systems` | [environments and DNS](../../07-deployment-and-tenants.md#3-environments-and-dns) | decided in the standard |
| Separate test and untrusted-content domains | tester | none | sign-in and tenants | open |

Rejected for this product: `auth.model-access.x.mess.systems`, `account.x.mess.systems`, `docs.model-access.x.mess.systems` (surface not listed for the product), `api.model-access-gov.x.mess.systems`.
