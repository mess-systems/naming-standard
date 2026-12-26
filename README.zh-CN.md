[English](README.md) | [Русский](README.ru.md) | **简体中文**

> **译文说明。** 本文为标准 v2.7 版本的译文，源提交 `a0be1b9`。英文文本为规范性文本：如有任何不一致，以英文版本为准。

# mess.systems 命名标准

**mess.systems** 的命名标准：为 DNS 名称、主机、代码仓库、镜像、存储桶、数据库、Kubernetes 对象、可观测性、机密路径以及身份（人员、管理员、服务账号、AI 智能体、工作负载）提供统一的命名语法。

这是一个持续演进的模板：在应用中接受检验和质疑，并随着理解的加深不断修订。可以直接使用，也可以根据贵组织的情况进行调整。

**状态：** v2.7，持续演进中。名称和规则仍可能变化；变更记录在下方的变更日志中。

## 为什么

名称是成本最低的架构决策，却也是修改成本最高的决策。当每个团队各自命名时，就会出现 DNS 中夹带产品名、访问规则藏在主机名里、机密按供应商组织、服务账号与 AI 智能体无法区分等问题。本标准按固定顺序从同一组少量维度推导出所有名称：**平面 (plane)、域 (domain)、能力 (capability)、产品 (product)、环境 (env)**。因此名称可以根据登记信息预测，并可进行自动化审查。

## 文件

| 文件 | 规定内容 |
|---|---|
| [01-naming-conventions.md](i18n/zh-CN/01-naming-conventions.md) | 字符规则、十个元数据键、DNS 语法、代码、对象形式（主机、仓库、镜像、存储桶、k8s、可观测性）、TLS、流程、拒绝规则 |
| [02-worked-example.md](i18n/zh-CN/02-worked-example.md) | 一个虚构组织将遗留名称（`grafana.corp.lan`、`vm042`、`secret/users/...`）迁移到本标准 |
| [03-secrets-conventions.md](i18n/zh-CN/03-secrets-conventions.md) | 机密管理器（OpenBao / HashiCorp Vault）的挂载点、路径、条目与字段、策略、认证角色、元数据 |
| [04-identity-conventions.md](i18n/zh-CN/04-identity-conventions.md) | 人员、管理员、紧急访问账号、服务账号、智能体、组与层级、SPIFFE、网状网络组、k8s RBAC、数据库角色、网关客户端 |
| [05-labels-and-tags.md](i18n/zh-CN/05-labels-and-tags.md) | 键值标签：成本标签、CI 运行器标签、Kubernetes 标签与注解、云标签、议题与 PR 标签、平台限制 |
| [06-endpoint-conventions.md](i18n/zh-CN/06-endpoint-conventions.md) | 员工设备：名称形式、配置档与形态、元数据、能力代码 `endpoint`、DNS、BYOD、PAW、拒绝情形 |
| [07-deployment-and-tenants.md](i18n/zh-CN/07-deployment-and-tenants.md) | 产品轮廓：产品、域、服务、实现；环境与 DNS；部署键、单元、租户、治理标签、OpenTelemetry、SPIFFE |
| [08-operations-objects.md](i18n/zh-CN/08-operations-objects.md) | 运维对象：Git 分支与标签、CI 与计划任务、备份与快照、虚拟机管理程序客户机、API 网关、DNS 记录、PostgreSQL 对象 |
| [schema/](schema/)、[catalog/](catalog/)、[tests/](tests/) | 可执行标准：JSON Schema、示例词汇、站点和公共 DNS 例外登记册、在 CI 中检查的黄金示例和名称示例 |
| [CONTRIBUTING.md](i18n/zh-CN/CONTRIBUTING.md) | 如何提出变更以及讨论规则 |
| [i18n/](i18n/) | 俄语与简体中文译文（参考性） |
| [LICENSE](LICENSE) | CC BY 4.0 |

建议先阅读[命名流程](i18n/zh-CN/01-naming-conventions.md#9-命名流程)和[编码示例](i18n/zh-CN/01-naming-conventions.md#11-编码示例)，再阅读[完整示例](i18n/zh-CN/02-worked-example.md)。

## 核心思想一览

- **两种 DNS 语法。** A 用于内部能力。B 将 `auth.mess.systems` 留给统一登录，将 `api.x.mess.systems` 留给展示平台。每个产品有自己的 API，例如 `api.model-access.x.mess.systems`。参见[公共名称](i18n/zh-CN/01-naming-conventions.md)。

- 员工通过 `vpn.mess.systems` 连接，然后从内部磁贴门户 `intranet.collab.corp.svc.mess.systems` 开始。连接 NetBird 后也可使用 `https://go.svc.mess.systems/help`。员工联系 `help@mess.systems`，客户联系 `support@mess.systems`。
- **一个实例，一个名称。** 别名是有时限的重定向。
- **名称不承载授权。** 标签用于路由和标识；访问权限来自组和策略（最小权限原则，[NIST SP 800-53 AC-6](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-06)）。
- **处处使用同样的十个元数据键**（`plane, domain, capability, product, env, owner, tier, scope, data_class, exposure`）。DNS 编码其中四个；其余由目录、机密元数据、k8s 标签和虚拟化平台标签承载。
- **身份类型在 ID 中可见。** 智能体不是服务账号：它们自主行动，需要一名负责的人类操作员 (operator)，并拥有自己的前缀和机密节点。
- **机密跟随其使用方存放**：每个平面一个挂载点，路径为 `<domain>/<capability>/<env>/<item>`，每个使用方身份一条策略。
- **三种组前缀**：`tier-`、`role-`、`app-`。
- **信任域不等于 DNS 区域**（[SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/)）。
- 所有对外标识符只使用**小写字母、数字、连字符**；仅在系统禁止连字符时使用 `snake_case`。
- **与产品无关。** 示例中提到的产品（IdP、机密管理器、网状 VPN、Git 托管平台、镜像仓库、仪表板……）只是可互换的示意，而非强制要求。

`mess.systems` 是本组织自己的域名，出现在示例中；调整使用时请替换为您自己的域名。

## 设计依据

本标准对照了 [RFC 1035](https://www.rfc-editor.org/rfc/rfc1035)、[RFC 1123](https://www.rfc-editor.org/rfc/rfc1123) 和 [RFC 9499](https://www.rfc-editor.org/rfc/rfc9499) 中的 DNS 约束，以及常见的企业实践：[Microsoft Cloud Adoption Framework 资源命名](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming)、[OpenBao](https://openbao.org/docs/concepts/policies/) 和 [Vault](https://developer.hashicorp.com/vault/docs/concepts/policies) 的策略与路径指南、[SPIFFE ID 规范](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md)、[Kubernetes 对象命名规则](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/)，以及 [NIST SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) 中的控制项 [AC-2](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-02)（账户管理）和 [AC-6](https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home?element=AC-06)（最小权限）。

经过质疑后保留的决策：

| 问题 | 决定 | 原因 |
|---|---|---|
| 生产环境中六级标签（`sso.iam.shared.svc.mess.systems`）是否太深？ | 保留 | RFC 1035 规定每个标签最多 63 个字符、整个名称最多 253 个字符。按名称签发 ACME 证书后，通配符深度只对无法使用 ACME 的端点有影响。深度换来的是可推导的名称 |
| `svc` 与 Kubernetes 的 `svc.cluster.local` 冲突？ | 保留 `svc` | 后缀不同，解析器也不同（见[语法 A](i18n/zh-CN/01-naming-conventions.md#31-语法-a内部)） |
| 私有伪顶级域（`.lan`、`.corp`、`.internal`）？ | 否，使用已注册域名的子域 | [ICANN 已将 `.internal` 保留为私人用途](https://www.icann.org/en/board-activities-and-meetings/materials/approved-resolutions-special-meeting-of-the-icann-board-29-07-2024-en#section2.a)（董事会决议 2024.07.29.06），因此原先“它未被保留”的理由不再成立。选择保持不变：已注册域名的子域具有可公开验证的所有权，不会与其他组织的名称冲突，并符合 [Microsoft 的建议](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/selecting-the-forest-root-domain)以及 [RFC 8375](https://www.rfc-editor.org/rfc/rfc8375) 和 [RFC 6761](https://www.rfc-editor.org/rfc/rfc6761) 背后的理由。`.local` 保留给 mDNS（[RFC 6762](https://www.rfc-editor.org/rfc/rfc6762)），永远不要使用 |
| 生产 DNS 省略环境，而主机/schema 中保留？ | 保留 | DNS 按区域缩写；资产清单则不缩写 |
| 共享的 LLM 网关即使被产品使用也只保留一个名称（`gateway.ai.corp`）？ | 保留 | 一个实例，一个名称；`gateway.ai.platform` 仅作保留，不签发 |

## 变更日志

### v2.7（当前）

本版本还包含作为 v2.6 准备、但未单独发布的变更。

- 公共 DNS 只提供生产环境：非生产环境没有公共名称，通过 `svc.mess.systems` 下的内部名称访问（[语法 B](i18n/zh-CN/01-naming-conventions.md#32-语法-b公共)、[环境与 DNS](i18n/zh-CN/07-deployment-and-tenants.md#3-环境与-dns)）。公共 DNS 允许的名称列表写在语法 B 中。
- 水平分割 DNS：公共 DNS 对 `svc.mess.systems` 和 `mgmt.mess.systems` 及其下的所有名称返回 `NXDOMAIN`；内部这两个区域不再进一步委派；内部证书只能由内部 CA 签发（[语法 A](i18n/zh-CN/01-naming-conventions.md#31-语法-a内部)）。
- `go.svc.mess.systems` 只使用内部 CA；公共 ACME 备选方案已删除（[员工短链接](i18n/zh-CN/04-identity-conventions.md#43-网状网络-dns)）。
- 员工磁贴门户仅在内部可用，地址为 `intranet.collab.corp.svc.mess.systems`；`work.mess.systems` 不再公开。`vpn.mess.systems` 是 `catalog/dns-exceptions.yaml` 中唯一的公共例外（[网状网络 DNS](i18n/zh-CN/04-identity-conventions.md#43-网状网络-dns)）。
- 演示门户没有公共名称：`demo.apps.mess.systems` 已删除，`apps.mess.systems` 门户形式已从语法 B 中移除。演示使用 `demo.gov.ext.svc.mess.systems`（[语法 B](i18n/zh-CN/01-naming-conventions.md#32-语法-b公共)）。
- 不使用 `.internal` 的理由已根据 ICANN 的保留决定更新（[设计依据](#设计依据)）。
- [PR #9](https://github.com/mess-systems/naming-standard/pull/9)：保留平台 X 的界面，产品 API 归属各自产品，统一客户和员工入口，员工使用私有 HTTPS 短链接。

- [连字符解析规则](i18n/zh-CN/01-naming-conventions.md#11-连字符解析规则)：平面和域代码是一个令牌，名称按位置解析，限定放在标签中而不是名称中。
- 基础设施即代码仓库命名为 `<plane>-<domain>-iac` 或 `<product>-<domain>-iac`，名称中不含工具或站点，每个仓库一对平面和域（[对象形式](i18n/zh-CN/01-naming-conventions.md#5-对象形式)）。
- 品牌的两个公共子区域：`apps.mess.systems`，以及用于产品（展示区）的 `x.mess.systems`；语法之外的公共名称只能通过登记册 `catalog/dns-exceptions.yaml`（[语法 B：公共](i18n/zh-CN/01-naming-conventions.md#32-语法-b公共)）。
- 站点代码登记在 `catalog/sites.yaml` 中，不含城市、地址或提供商（[环境与站点](i18n/zh-CN/01-naming-conventions.md#44-环境与站点)）。
- database、ssh 和 pki 引擎的挂载点、角色和签发者（[kv 以外的引擎](i18n/zh-CN/03-secrets-conventions.md#21-kv-以外的引擎)）。
- 产品访问组 `app-<product>-<access>`（[产品访问组](i18n/zh-CN/04-identity-conventions.md#34-产品访问组)）；网状网络组 `router-<site>`；网状网络策略、规则、状态检查、网络、资源、设置密钥和名称服务器组的名称（[网状 VPN 组](i18n/zh-CN/04-identity-conventions.md#4-网状-vpn-组)）。
- IdP realm、智能体和人员工具的 OIDC 客户端、令牌受众以及令牌交换中的行为者（[IdP 对象](i18n/zh-CN/04-identity-conventions.md#6-idp-对象)）。
- [临时数据库用户](i18n/zh-CN/04-identity-conventions.md#111-临时数据库用户)：`v_<auth>_<identity>_<role>_<ts>_<rand6>`，最多 63 个字符，绝不整体截断。
- 产品轮廓：发布在 `x.mess.systems` 中的产品、关于虚构产品 X 的说明以及术语“组织边界”（[部署与租户](i18n/zh-CN/07-deployment-and-tenants.md)）。
- 新部分[运维对象](i18n/zh-CN/08-operations-objects.md)。
- 网状网络协调器的编码示例改用 NetBird（`shared-net-netbird`）。
- 可执行标准：`catalog/sites.yaml`、`catalog/dns-exceptions.yaml`、`tests/names/` 和 `tests/check_names.py`，在 CI 中检查。

### v2.5

- 产品轮廓新增关于基础设施对象的[第 12 节](i18n/zh-CN/07-deployment-and-tenants.md#12-产品的基础设施对象v25)。企业轮廓（第 01 至 06 部分）不变。
- 共享资源使用 `prd`、`nonprod` 或 `sandbox`。单一环境始终使用短代码。
- 集群与节点池（`<product>-k8s-<env-or-class>`、`-multi`）、容器镜像与标签、多角色主机（元数据 `roles`）、IaC 栈与 state 键、存储桶（提供商要求全局名称时可加 `<org>-` 前缀）的形式。
- 产品 `platform` 与企业服务之间的边界规则；新增平台服务 `iac`，CI 运行器作为 `ci` 的组件 `runner`。
- 外部系统签发的访问令牌的命名及必需元数据（`owner`、`consumer`、`expires`）。
- 可执行标准：目录键 `class`、`reserved_alias`、`global_bucket_names`；schema 字段 `names`、`roles`；golden 测试“一个对象，一个环境代码”。

### v2.4

- 新增第二个轮廓。**企业轮廓**（内部服务、设备；第 01 至 06 部分）不变。面向云原生产品的新**产品轮廓**见[部署与租户](i18n/zh-CN/07-deployment-and-tenants.md)：产品、域、服务和实现是独立概念；服务在产品内唯一；共享平台服务属于产品 `platform`。
- 部署键 `provider`（自有基础设施为 `own`）、`jurisdiction`、`region`、`site`、`cell`、`tenant-scope`；只有 `cell`（及专用租户键）进入名称。租户由三个不透明键标识（运营方、法律实体、最终客户）。`residency` 是必填标签。
- 产品轮廓在内部 DNS 中写出 `prd`；面向客户的公共名称保持 `api.<product-domain>` 和 `api.stg.<product-domain>`。新环境代码 `sbx`（仅产品轮廓）。
- 治理标签分为必填、条件和派生，并与[标签与标记](i18n/zh-CN/05-labels-and-tags.md)协调。
- OpenTelemetry 映射（`service.namespace` = `<product>.<domain>`），以及 prod、non-prod 和沙箱各自独立的 SPIFFE 信任域。
- 可执行标准：`schema/`、`catalog/`、`tests/golden/` 和 CI 检查。
- 源于对本标准的一次外部评审。

### v2.3

- 新增域 `device`（员工设备、设备侧代理、虚拟桌面）；能力 `endpoint` 从 `infra` 移入该域。技术雷达和软件目录已使用 `device` 作为类别，一个代码两处通用。
- 新增能力代码：`vdi`（服务器侧虚拟工作场所，域 `device`）和 `assistant`（AI 助手聊天，域 `ai`）。

### v2.2

- 新增[终端约定](i18n/zh-CN/06-endpoint-conventions.md)：员工笔记本和台式机命名为 `<profile>-<form>-<asset-id>`（配置档 `std`、`eng`、`paw`；形态 `lt`、`dt`；6 字符不透明资产 ID），不建服务 DNS 记录，含 BYOD 规则，PAW 是设备类别而非层级。
- 在 `infra` 行新增能力代码 `endpoint`（设备侧）。
- 工作站的 SPIFFE 节点示例改为 `node/std-lt-a1b2c3`，绝不使用用户名。

### v2.1

- 新增[标签与标记](i18n/zh-CN/05-labels-and-tags.md)：统一的键值语法，必填成本标签（`cost-center`、`owner`、`env`、`capability`），带用途、隔离级别以及所有组织可见的 `default` 运行器的 CI 运行器标签，Kubernetes 标签与注解，云标签，以 `prefix/value` 形式的议题与 PR 标签。
- 云和虚拟化平台标签使用原生键值标签；仅在平台不支持时使用 `<key>-<value>`。
- `data_class` 在标签中写作 `data-class`。

### v2

- 多词代码使用连字符连接（`data-catalog`、`hub-cache`、`service-desk`），绝不直接拼接。
- 能力代码在**所有**域中唯一（例如文档数据库是 `docstore` 而不是 `docs`；LLM 链路追踪是 `llm-traces` 而不是 `traces`；AI 护栏 (guardrail) 是 `guard` 而不是 `policy`）。
- 公共区域 `apps.<brand>` 被定义为语法 B 下的 `ext` 区域。
- 主机形式增加了前置的站点代码：`<site>-<plane>-<domain>-<product>-<env>-<NN>`。
- 新增[机密](i18n/zh-CN/03-secrets-conventions.md)和[身份](i18n/zh-CN/04-identity-conventions.md)规范；同一套元数据标签处处适用。
- SPIFFE 信任域为组织本身（`spiffe://mess.systems`），路径为 `/<plane>/<domain>/<capability>`。
- 明确规则：DNS 标签绝不作为授权依据。

### v1

- 能力优先的内部语法、浅层的公共语法、平面作为第一隔离维度、一个实例对应一个 URL、提供商作为目录 ID。

## 待解决问题

- 通用的切换操作手册（DNS、机密挂载点、SPIFFE 信任域的切换顺序）。完整示例中的[切换顺序](i18n/zh-CN/02-worked-example.md#8-切换顺序)给出了一个草案。
- `obs` 是继续作为独立的域，还是并入 `infra`。
- cloud.ru Evolution 的标签限制尚未在公开文档中确认；在此之前，[标签与标记](i18n/zh-CN/05-labels-and-tags.md)沿用 Tag Management Service 的限制。

## 讨论与贡献

- **问题、想法、“X 应该怎么命名？”**：请在 [GitHub Discussions](https://github.com/mess-systems/naming-standard/discussions) 中发起讨论。
- **具体的变更提案**（新代码、规则变更、示例错误）：使用 *Proposal* 模板提交 [Issue](https://github.com/mess-systems/naming-standard/issues)，然后提交 pull request。
- 请先阅读 [CONTRIBUTING.md](i18n/zh-CN/CONTRIBUTING.md)，特别是发布前检查清单：切勿在 issue、讨论或示例中发布真实的内部主机名、IP 地址、机密或个人数据。

## 翻译

- 英文文本为规范性文本；如有任何不一致，以英文版本为准。
- 译文存放在 `i18n/<lang>/` 下，文件名与英文相同：俄语在 `i18n/ru/`，简体中文在 `i18n/zh-CN/`。翻译后的 README 为仓库根目录下的 `README.ru.md` 和 `README.zh-CN.md`。
- 只翻译说明性文字。名称、令牌、代码、FQDN、路径和代码块在所有语言中保持一致。
- 每份译文在开头注明其所对应的英文源提交。如需更新译文，请按照 [CONTRIBUTING.md](i18n/zh-CN/CONTRIBUTING.md) 中的*翻译*一节操作。

## 许可证

文本采用 [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE) 许可（[官方中文说明](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)）。您可以共享和改编本文本，包括用于商业目的，但须注明出处："mess.systems naming standard (https://github.com/mess-systems/naming-standard), CC BY 4.0"。
