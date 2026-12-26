"""Check name examples and the site and public DNS exception registers.

This is a test, not a tool: it checks that the forms documented in parts 01, 03,
04 and 08 and the example names agree. Codes are read from the tables of
01-naming-conventions.md and from catalog/, so the text stays the source.
Run: python tests/check_names.py
"""
import datetime, glob, re, sys
from urllib.parse import urlsplit
import yaml

ROOT = __file__.rsplit("/tests/", 1)[0]
DOC = open(f"{ROOT}/01-naming-conventions.md", encoding="utf-8").read()


def table_codes(heading):
    """First-column codes of the table under a heading of 01."""
    part = DOC.split(heading, 1)[1].split("\n### ", 1)[0]
    return set(re.findall(r"^\| `([a-z][a-z0-9-]*)` \|", part, re.M))


def capability_codes():
    part = DOC.split("### 4.3 Capability codes", 1)[1].split("\n### ", 1)[0]
    codes = {}
    for domain, row in re.findall(r"^\| `([a-z-]+)` \| `([^`]+)` \|", part, re.M):
        for code in row.split():
            if code in codes:
                raise ValueError(f"duplicate capability: {code}")
            codes[code] = domain
    return codes


products = yaml.safe_load(open(f"{ROOT}/catalog/products.yaml"))["products"]
envs = yaml.safe_load(open(f"{ROOT}/catalog/environments.yaml"))["environments"]
sites = yaml.safe_load(open(f"{ROOT}/catalog/sites.yaml"))["sites"]
exceptions = yaml.safe_load(open(f"{ROOT}/catalog/dns-exceptions.yaml"))["exceptions"]

PLANES = table_codes("### 4.1 Planes") - {"product"}
DOMAINS = table_codes("### 4.2 Domains") | {d for p in products.values() for d in p["domains"]}
CAPABILITY_DOMAIN = capability_codes()
CAPABILITIES = set(CAPABILITY_DOMAIN)
cells = yaml.safe_load(open(f"{ROOT}/catalog/deployment.yaml"))["cells"]
dns = yaml.safe_load(open(f"{ROOT}/catalog/public-dns.yaml"))
mail = yaml.safe_load(open(f"{ROOT}/catalog/mail.yaml"))
go = yaml.safe_load(open(f"{ROOT}/catalog/go.yaml"))
links = go["links"]
GO_HOST = "go.svc.mess.systems"
GO_BASE = f"https://{GO_HOST}/"
actors = yaml.safe_load(open(f"{ROOT}/tests/branch-actors.yaml"))["actors"]
ENVS = set(envs)
# Words that read as a tool or an exposure, never as an identity, site or code.
TOOL_WORDS = {"ansible", "terraform", "tofu", "opentofu", "netbird", "cursor", "ide", "proxmox", "onprem", "cloud"}
EXPOSURE_WORDS = {"admin", "admins", "private", "public", "internal", "external"}
# The kind of change is a pull request label, never the first part of a branch (08).
CHANGE_WORDS = {"feature", "feat", "fix", "bugfix", "hotfix", "docs", "chore", "release"}

CODE = r"[a-z][a-z0-9]*"
WORDS = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
TS = r"20\d{6}t\d{6}z"
IDENTITY = (r"(?:agent-" + WORDS + r"|user-" + CODE + r"-" + CODE + r"|svc-" + WORDS
            + r"|" + CODE + r"(?:\." + CODE + r")?(?:-adm)?)")
SITE_RE = re.compile(r"^[a-z][a-z0-9]{1,3}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def grammar_a(name):
    if name == GO_HOST:
        return (go["entry"] == GO_HOST and go["canonical"] == "go.collab.corp.svc.mess.systems"
                and grammar_a(go["canonical"]))
    labels = name.split(".")
    if labels[-3:] != ["svc", "mess", "systems"] or len(name) > 253:
        return False
    parts = labels[:-3]
    if not 3 <= len(parts) <= 5 or any(len(x) > 63 or not re.fullmatch(WORDS, x) for x in parts):
        return False
    service, domain, *tail = parts
    if tail[0] in PLANES - {"platform"}:
        if len(tail) == 2 and (tail[1] == "prd" or "corp" not in envs.get(tail[1], {}).get("contours", [])):
            return False
        return len(tail) <= 2 and service != "endpoint" and CAPABILITY_DOMAIN.get(service) == domain
    if len(tail) not in (2, 3):
        return False
    product, env = tail[-2:]
    if "product" not in envs.get(env, {}).get("contours", []):
        return False
    if len(tail) == 3 and cells.get(tail[0], {}).get("product") != product:
        return False
    entry = products.get(product, {})
    services = entry.get("domains", {}).get(domain, [])
    if service in services:
        return True
    return any(service == f"{base}-{component}" for base in services
               for component in entry.get("components", {}).get(base, []))


PLATFORM_SURFACES = set(dns["platform"])
PRODUCT_SURFACES = {"www", "app", "api", "docs", "status"}
VENDORS = set(dns["vendor_words"])
SEGMENTS = {"b2c", "b2b", "b2g", "gov"}
DNS_ENVS = {code for code, env in envs.items() if env["class"] != "prd" and "product" in env["contours"]}
ALIASES = {env["reserved_alias"] for env in envs.values() if "reserved_alias" in env}
RESERVED_PRODUCTS = (PLATFORM_SURFACES | PRODUCT_SURFACES | set(dns["reserved"]) | CAPABILITIES
                     | ENVS | ALIASES | PLANES | {"apps", "x", "svc", "prod", "local", "cluster"})


def public_label(label):
    return (len(label) <= 63 and bool(re.fullmatch(WORDS, label))
            and not (VENDORS | SEGMENTS | EXPOSURE_WORDS).intersection(label.split("-")))


def product_code(code):
    return public_label(code) and code not in RESERVED_PRODUCTS


BOOTSTRAP = {
    "vpn.mess.systems": "mesh.net.shared.svc.mess.systems",
    "work.mess.systems": "sso.iam.shared.svc.mess.systems",
}


def exception_name(name):
    # Exceptions can only expose an exact bootstrap host, never an application.
    return all(public_label(label) for label in name.split(".")) and name in BOOTSTRAP


def public_dns(name, register=True, entries=exceptions):
    """Public web hosts only. Mail record owners have their own grammar."""
    labels = name.split(".")
    if labels[-2:] != ["mess", "systems"] or len(name) > 253:
        return False
    rest = labels[:-2]
    if not all(public_label(label) for label in rest):
        return False
    if register and exception_name(name) and any(e.get("name") == name and e.get("canonical") == BOOTSTRAP[name] for e in entries):
        return True
    if rest in (["www"], ["auth"], ["x"], ["auth", "stg", "x"]):
        return True
    if len(rest) == 2 and rest[1] == "apps":
        return rest[0] in dns["portals"] and rest[0] in CAPABILITIES
    if not 2 <= len(rest) <= 4 or rest[-1] != "x":
        return False
    if rest[0] in PLATFORM_SURFACES and (len(rest) == 2 or len(rest) == 3 and rest[1] in DNS_ENVS):
        return True
    product, left = rest[-2], rest[:-2]
    entry = products.get(product, {})
    if not product_code(product) or entry.get("public_domain") != f"{product}.x.mess.systems":
        return False
    return not left or (left[0] in PRODUCT_SURFACES and left[0] in entry["surfaces"]
                        and (len(left) == 1 or left[1] in DNS_ENVS))


def mailbox(name):
    local, _, domain = name.partition("@")
    return name in mail["inboxes"] or local in mail["streams"].get(domain, {}).get("senders", {})


def mail_dns(name):
    # A selector is a label, not a literal wildcard.
    first, _, suffix = name.partition(".")
    if first == "_dmarc":
        return suffix in mail["streams"]
    if suffix.startswith("_domainkey."):
        return (bool(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", first))
                and suffix.removeprefix("_domainkey.") in mail["streams"])
    return name in mail["streams"] or any(name == stream["return_domain"] for stream in mail["streams"].values())


def go_target(link, approved=None):
    if approved is None:
        approved = go["approved_external"]
    if not isinstance(link.get("reason"), str) or not link["reason"].strip():
        return False
    url = link.get("target", "")
    if not re.fullmatch(r"role-" + WORDS, link.get("owner", "")):
        return False
    if not re.fullmatch(r"https://[a-z0-9.-]+(?:/[^\s\\]*)?", url):
        return False
    host = urlsplit(url).hostname
    if not host or len(host) > 253 or "." not in host:
        return False
    if host in {GO_HOST, go["canonical"]}:
        return False
    if host.endswith(".svc.mess.systems"):
        return grammar_a(host)
    return link.get("external") is True and url in approved and all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in host.split(".")
    )


def go_link(name):
    if not name.startswith(GO_BASE):
        return False
    word = name[len(GO_BASE):].removesuffix("+")
    return len(word) <= 32 and bool(re.fullmatch(WORDS, word)) and go_target(links.get(word, {}))


def secrets_mount(name):
    if name in {"pki-root/", "pki-int/", "transit/"}:
        return True
    if not name.endswith("/"):
        return False
    owner = name[:-1]
    for prefix in ("database-", "ssh-"):
        if owner.startswith(prefix):
            return owner.removeprefix(prefix) in PLANES | set(products)
    return owner in PLANES | set(products)


def product_secret(name):
    parts = name.split("/")
    if len(parts) not in (5, 6) or not all(re.fullmatch(WORDS, x) for x in parts):
        return False
    product, domain, service, *cell, env, item = parts
    if service not in products.get(product, {}).get("domains", {}).get(domain, []):
        return False
    return grammar_a(".".join([service, domain, *cell, product, env, "svc.mess.systems"]))


def iac_repo(name):
    base = re.sub(r"-(roles|modules)$", "", name)
    if not base.endswith("-iac") or set(base.split("-")).intersection(TOOL_WORDS | set(sites)):
        return False
    owner, sep, domain = base[:-4].rpartition("-")
    if not sep:
        return domain in DOMAINS
    if owner in products:
        return domain in products[owner]["domains"]
    return owner in PLANES and domain in table_codes("### 4.2 Domains")


def temp_user(name):
    m = re.fullmatch(r"v_(oidc|spire|k8s|approle)_([a-z0-9_]+)_(" + TS + r")_([a-z0-9]{6})", name)
    return bool(m) and len(name) <= 63 and "__" not in name


GROUP = r"(?:zone-" + CODE + r"|tier-" + WORDS + r"|role-" + WORDS + r"|svc-" + WORDS + r"|egress-" + CODE + r"|site-" + CODE + r"|router-" + CODE + r"|app-" + WORDS + r")"
CHECKS = {
    "branch": lambda n: n == "main" or bool(re.fullmatch(r"release/v\d+\.\d+", n)) or bool(re.fullmatch(r"(" + IDENTITY + r")/(?:\d+-)?([a-z0-9-]{1,40})", n))
        and n.split("/")[0] in actors
        and n.split("/")[0] not in TOOL_WORDS | EXPOSURE_WORDS | CHANGE_WORDS | set(products) | DOMAINS | CAPABILITIES,
    "snapshot": lambda n: bool(re.fullmatch(WORDS + r"-(" + "|".join(ENVS) + r")-" + TS, n)),
    "temp-user": temp_user,
    "iac-repo": iac_repo,
    "mesh-policy": lambda n: bool(re.fullmatch(GROUP + r" -> " + GROUP + r"(?: \((?:tcp|udp)\))?", n)),
    "mesh-rule": lambda n: bool(re.fullmatch(r"(?:[a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*|(?:tcp|udp)-\d{1,5})", n)),
    "posture-check": lambda n: bool(re.fullmatch(r"posture-" + CODE + r"-" + WORDS, n)),
    "mesh-resource": lambda n: bool(re.fullmatch(WORDS, n)) and n.split("-")[0] in sites,
    "mesh-group": lambda n: bool(re.fullmatch(GROUP, n)) and n not in {"admins", "devs"},
    "secrets-mount": secrets_mount,
    "product-secret": product_secret,
    "mail-domain": lambda n: n in mail["streams"],
    "mail-return": lambda n: any(n == stream["return_domain"] for stream in mail["streams"].values()),
    "mail-mx": lambda n: mail["streams"].get(n, {}).get("mx") is True,
    "go-target": go_target,
    "product-code": product_code,
    "exception-name": exception_name,
    "go-link": go_link,
    "mailbox": mailbox,
    "mail-dns": mail_dns,
    "public-dns": public_dns,
    "internal-dns": grammar_a,
}

failures = 0

# Validate showcase registrations even when a code would parse as a platform host.
for product, entry in products.items():
    domain = entry.get("public_domain", "")
    if domain == "mess.systems" or domain.endswith(".mess.systems"):
        if (not product_code(product) or not set(entry.get("surfaces", [])) <= PRODUCT_SURFACES
                or not entry.get("support_queue")
                or domain != f"{product}.x.mess.systems" or not public_dns(domain, register=False)):
            print(f"FAIL catalog/products.yaml {product}: invalid showcase domain")
            failures += 1

for word in links:
    if not re.fullmatch(WORDS, word) or not go_link(GO_BASE + word):
        print(f"FAIL invalid short link: {word}")
        failures += 1
for stream in mail["streams"].values():
    for reply in stream["senders"].values():
        if reply not in mail["inboxes"]:
            print(f"FAIL unknown reply mailbox: {reply}")
            failures += 1

# Registers.
for code, s in sites.items():
    errs = [] if SITE_RE.match(code) else ["site code form"]
    errs += [] if s.get("kind") in {"own", "cld"} else ["site kind"]
    errs += [] if str(s.get("owner", "")).startswith(("role-", "tier-")) else ["site owner group"]
    ok = not errs
    failures += not ok
    print(("ok   " if ok else "FAIL ") + f"catalog/sites.yaml {code}" + ("" if ok else f": {errs}"))
if sorted(e.get("name", "") for e in exceptions) != sorted(BOOTSTRAP):
    failures += 1
    print("FAIL missing, duplicate or unexpected bootstrap host")
for e in exceptions:
    errs = [k for k in ("name", "canonical", "reason", "owner", "review") if k not in e]
    if not errs:
        if not exception_name(e["name"]) or not public_dns(e["name"]):
            errs.append("invalid public exception name")
        if public_dns(e["name"], register=False):
            errs.append("name is already in grammar B, no exception needed")
        if not grammar_a(e["canonical"]):
            errs.append("canonical is not a grammar-A name")
        if not str(e["owner"]).startswith(("role-", "tier-")):
            errs.append("owner is not a group")
        if not isinstance(e["review"], datetime.date) and not DATE_RE.match(str(e["review"])):
            errs.append("review is not a date")
    ok = not errs
    failures += not ok
    print(("ok   " if ok else "FAIL ") + f"catalog/dns-exceptions.yaml {e.get('name')}" + ("" if ok else f": {errs}"))

# Name examples.
examples = glob.glob(f"{ROOT}/tests/names/*.yaml") + glob.glob(f"{ROOT}/tests/golden/public-dns/*.yaml")
for path in sorted(examples):
    for case in yaml.safe_load(open(path))["cases"]:
        if case["kind"] == "go-target":
            valid = go_target(case["name"], case.get("approved"))
        elif case.get("registered"):
            entry = {"name": case["name"], "canonical": BOOTSTRAP["vpn.mess.systems"]}
            valid = public_dns(case["name"], entries=[entry])
        else:
            valid = CHECKS[case["kind"]](case["name"])
        ok = valid != bool(case.get("invalid"))
        failures += not ok
        label = f"{path.rsplit('/', 1)[1]} {case['kind']} {case['name']}"
        print(("ok   " if ok else "FAIL ") + label + ("" if ok else (" accepted" if valid else " refused")))

sys.exit(1 if failures else 0)
