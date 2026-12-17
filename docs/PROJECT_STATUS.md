# 项目状态 — Gambling Community

- 2026-11-21 新建空仓库 `119shenhao/gambling`，main 仅有项目入口，dev 进行源码移植。
- 采用 `spine-community/main` 通用代码，并改造产品命名、分类、SEO 域名、统一身份登录新用户映射。
- 所有原站 D1/R2、Google OAuth、采集/同步生产任务均未迁入；新站仅能本地使用独立 D1。公开站点及生产 OAuth 尚未配置。
- 尚需：CI 与本地 D1 验收、领域旧字段全面清理、隐私与社区规则、完整多语言校对、创建预览 D1、注册 Identity Center 开发客户端、真实 Google SSO 双论坛场景、内容安全与生产部署审批。
- 本阶段复制代码并非宣称新站已正式发布。

## 2026-11-21 初次源码移植验收

- 开发分支提交：`a2b33624bc74813c280bddeccff8ac3a3fc10d7a`，共 80 个文件。
- [GitHub Actions 首轮 CI #44881408456](https://github.com/119shenhao/gambling/actions/runs/44881408456)：**成功**。`npm ci`、`npm run verify`（TypeScript + 产品隔离/品牌自动检查）、`npm run db:local`（全部独立本地 D1 迁移）、`npm run build`（前端版本化构建）全部完成。
- 此结果证明源码可以在 CI 中通过检查与本地迁移，**不证明浏览器端所有业务交互、真实 Google/Identity Center 登录、Cloudflare 预览或生产已经可用**。
- 不复制原站已验证的 Google 域名证明页面、Cloudflare D1/R2 绑定、远端采集/同步 Actions；原数据没有导入。
- 技术债：仍存在源项目兼容字段（如 `body_part` / `symptom_duration_days`），其业务 UI 已初步隐藏/简化；应逐步清理并完成真实端到端回归。源项目大规模医疗业务测试不能直接当作新站验收。

## Cloudflare 资源已创建（用户确认；待 UUID 回读）

用户 2026-11-21 表示已经创建 Worker `gambling-community`、开发/生产 D1 `gambling-community-dev` / `gambling-community-prod` 和开发/生产 R2 `gambling-community-public-dev` / `gambling-community-public-prod`。

- dev 的 `wrangler.jsonc` 已新增正确的 Preview / Production R2 绑定和分环境 `APP_ENV`，不包含任何原 Spine 的资源 ID。
- 暂**没有** Cloudflare 控制台 API 授权，不能独立核实新 D1 UUID、Worker 生产/预览构建状态或 R2 存在情况。资源创建按用户确认记载，不能宣称已经远程绑定或迁移。
- 新 D1 的 UUID 仍必须取自 Cloudflare D1 详情页面；获得两个真实 UUID 后，单独绑定两套数据库并在开发预览执行版本化迁移。**开发验证前不做生产迁移**。
- R2 只是绑定到环境；公开 JSON 读取/回填仍关闭，待开发端流程和 CDN 域名验收后才开启。
- 详细操作及避免手工运行的开发迁移流程见 [CLOUDFLARE_SETUP.md](CLOUDFLARE_SETUP.md)。

- 2026-11-21 已准备预览 D1 自动迁移安全门禁 `scripts/preview-migrate.mjs`：仅 Cloudflare 的 dev Preview，核对 D1 UUID、名称及独立绑定后执行；UUID 尚未提供时不运行远程 SQL。生产迁移未授权。

## 2026-11-21 D1 真实 ID 绑定

用户提供的 Cloudflare D1 控制台截图明确显示：

- 开发 D1：`gambling-community-dev`，UUID `a92cf620-2a0b-46e1-a0ff-2e0c94218f37`。
- 生产 D1：`gambling-community-prod`，UUID `7bba9ada-589f-493b-8fcf-60265fc0efac`。

两套 UUID 均已加入 `dev/wrangler.jsonc` 的对应 Preview 与 Production 分环境绑定。新建 `wrangler.preview-migrations.jsonc` 仅指向开发 D1 的 UUID；`scripts/preview-migrate.mjs` 以两个已确认的 UUID 和环境分支为白名单安全验证。

**注意**：只完成源码配置/提交，并非已连接 Cloudflare API 实际迁移。开发远程迁移将在合规 Cloudflare dev Preview Build 中运行，待查看实际部署日志和数据库状态；生产库始终不执行迁移。

## 2026-11-21 D1 配置提交后验证

- 开发配置提交 [`99fbc46aae68258c05c47feefa533c8ed47487d5`](https://github.com/119shenhao/gambling/commit/99fbc46aae68258c05c47feefa533c8ed47487d5)，将用户截图确认的独立开发/生产 D1 UUID 分别绑定，自动迁移专用配置只指向开发库。
- [GitHub Actions #44882745486](https://github.com/119shenhao/gambling/actions/runs/44882745486)：**通过**。包含 `npm ci`、`npm run verify`、`npm run db:local` 与 `npm run build`。
- 该 GitHub Actions 不持有 Cloudflare 远端数据库写入权限，`scripts/preview-migrate.mjs` 在非 Cloudflare dev Preview 构建中安全跳过；CI 通过**不能当成远端 D1 已迁移**。
- 云端 Worker Preview URL、Cloudflare Build 实际日志、D1 表数量和 `/api/health` 仍未验证。继续开发前应提供该 Worker 的实际 Preview URL 或 Cloudflare Build 截图；之后再判断远程迁移、Worker 与真实身份联调的下一步。

## 2026-11-21 GitHub 仓库更名

- 用户已将本项目仓库更正为 **`119shenhao/gambling`**；GitHub Connector 检查新旧 URL 均解析到仓库 ID `1466297378`。不是另建仓库，分支与提交历史保持不变。
- 本项目文档、GitHub Actions 历史链接与固定入口均更新为新仓库地址。
- Cloudflare Worker `gambling-community`、两套 D1 和 R2 名称及 UUID 均保持原样，不能为了仓库更名重建。
- Cloudflare Git 构建集成可能需核对仓库连接是否同步更新；仅仓库改名**不等于**已经验证 Cloudflare Preview 部署或远程迁移。

## 2026-11-21 全仓库移植残留审计

完整检查 `dev` 下全部 83 个文件，确认 GitHub 旧仓库拼写已移除（测试中禁止回归的正则除外）；额外发现并修复了旧站的后台预览确认值、网页侧栏品牌、公开 JSON CDN 备用主机、Projection 默认来源域名、失效 Header 名、公开分享站点名称、下载文件名、PV Cookie/哈希前缀及界面本地储存键。

- `PUBLIC_CONTENT_ORIGIN` 仅在确认**实际**新论坛 Preview URL 后由开发环境配置；新的 `gambling-data-dev.nbn369.com` / `gambling-data.nbn369.com` 均为规划，不代表已建立 DNS/CDN。公开 JSON 功能继续关闭。
- 现有 `public/i18n.js` 的旧词库基础字典包含少量脊椎/医疗专用旧字符串，实际主要页面采用后置 `gamblingCopy` 覆盖；在公开发布前仍需完成全语言键覆盖核对和专业人工校对，不得宣称国际化完全验收。
- 已添加残留回归自动测试，并验证前后端 `gambling-community-dev` 的危险操作确认值保持一致。

## 下一阶段：统一身份认证准备

已在 `dev/wrangler.jsonc` 中分别声明公开的身份签发者与独立 Client ID：开发 `gambling-community-dev` 使用开发 Identity Center，正式 `gambling-community-prod` 使用生产 Identity Center。两套登录均保持 `IDENTITY_LOGIN_ENABLED=false`，不包含密钥或猜测的回调 URI。**这不是注册完成，也不是登录已可用**。需要先获得 Cloudflare 实际 Preview URL，确认新项目自动构建的成功日志，再注册开发 Identity Center Client，受控配置 Secret、开启登录并进行真人验证。不得复用 Spine 已登记的客户端及密钥。

## 2026-11-21 开发与生产 URL 确认

用户提供实际开发入口 `https://dev-gambling-community.119shenhao.workers.dev/`、生产入口 `https://gambling.nbn369.com/`。已写入 `wrangler.jsonc` 的独立 Identity Center 精确回调准备值，登录仍关闭，生产尚未部署。新增 GitHub Actions 在线只读开发站 Smoke，用于检查首页、`/api/health` 的 Preview+D1 Ready、robots 禁索引及旧 Google 登录禁用。等待实际运行结果，不得用 GitHub CI 本地 D1 成功冒充远程已迁移。

## 2026-11-21 开发站在线 Smoke 与 Identity Center 客户端登记

- 用户确认开发网址 `https://dev-gambling-community.119shenhao.workers.dev/`、生产网址 `https://gambling.nbn369.com/`，开发与生产精确回调 URI 已写入 `dev/wrangler.jsonc`，均**未启用登录**。
- [在线 Smoke #44883988827](https://github.com/119shenhao/gambling/actions/runs/44883988827) 由 GitHub Actions Runner 对开发站真实 HTTP 访问：`/api/health` HTTP 200、`environment=preview`、`status=ok`、`databaseConfigured=true`、`databaseReady=true`；首页包含 Problem Gambling、robots.txt 为 `Disallow: /`、旧直连 Google 登录端点为 410；这些都**线上通过**。
- [本地 CI #44883988728](https://github.com/119shenhao/gambling/actions/runs/44883988728) 成功，含 TypeScript、独立本地 D1 迁移和构建。
- [Identity Center DEV 客户端登记 #44884259846](https://github.com/119shenhao/identity-center/actions/runs/44884259846) 成功：`identity-center-dev` 中创建/校验 `gambling-community-dev`（web_confidential、status=disabled），唯一回调 `https://dev-gambling-community.119shenhao.workers.dev/api/auth/identity/callback`；没有创建 Secret、没有开启认证，也没有写入认证中心生产 D1。
- 参考已验收 Spine 的跨 Worker OAuth 经验，为新论坛补上 `global_fetch_strictly_public` Worker 兼容选项（仅在 dev 源码上改动）。
- **待办**：为客户端生成独立随机 Secret，原文只保存在新的开发 Worker Cloudflare Secret，Identity Center 开发库只保存摘要；验证匹配并启用开发客户端，最后才打开论坛 `IDENTITY_LOGIN_ENABLED`，检查真实 Google 登录与会话。禁止直接使用 Spine Client/Secret。开发用户真实验收之前不变更生产登录、生产 D1 或正式站发布。

## 2026-11-21 One-time DEV OAuth Secret bootstrap 代码准备

- 新增 `scripts/provision-dev-identity.mjs` 和仅指向 Identity Center DEV D1 的 `wrangler.identity-dev-provision.jsonc`。脚本只允许在 `WORKERS_CI=1` 且分支 `dev`、严格核对 Worker/两套环境 D1 ID/Client ID/Callback 并确认中心客户端 Disabled 后执行。
- 用开发 Cloudflare Preview Worker Secret 命令安全保存随机 48 字节服务端凭据；不在 Git、聊天、日志或 D1 存储明文；在两个 DEV D1 仅保存 SHA-256 Base64URL 摘要，并在身份中心中注册一致摘要。**不启用客户端或登录，也不修改生产。**
- 本提交仅准备脚本并加静态/语法测试，尚未挂到 Cloudflare 构建；下一步先看 CI 通过，再短暂启用一次性开发构建入口，取得真实 Cloudflare 回执，成功后移除一次性调用。若 Cloudflare build 权限不足则暂停，不索取明文 Secret。

## 2026-11-21 DEV SSO Secret 与客户端激活验证

- DEV 论坛 Cloudflare Preview Build 安全运行一次性 Secret bootstrap。独立随机 Secret 原文仅写入预览 Worker，两个开发 D1 只存 SHA-256 Base64URL 摘要；[身份中心只读验收 #44885090134](https://github.com/119shenhao/identity-center/actions/runs/44885090134) 检查了唯一有效摘要和禁用状态，结果成功。
- 已从 `scripts/prepare-build.mjs` 移除一次性 bootstrap 的自动调用，后续普通构建不会再次生成或轮换 Secret；保留脚本但不自动执行。
- [Identity Center DEV 客户端激活 #44885210412](https://github.com/119shenhao/identity-center/actions/runs/44885210412) 成功：`gambling-community-dev` 已启用，有效摘要唯一、回调唯一且精确匹配。未动生产认证中心/论坛数据。
- 将 `dev/wrangler.jsonc → previews.vars.IDENTITY_LOGIN_ENABLED` 开启，仅开发 Preview，正式站仍关闭。通过新工作流 `dev-oauth-smoke.yml` 在线验证 `/api/me`、授权码登录重定向和 PKCE、无状态回调拒绝、旧 Google 直连 410；**真人 Google 回跳尚待用户验收**。

## 2026-11-21 DEV OAuth 线上预登录自动验收通过

- [Gambling DEV OAuth pre-login smoke #44885314371](https://github.com/119shenhao/gambling/actions/runs/44885314371)：**通过**。真实访问开发站 `/api/me` 返回 `identityConfigured=true`；`/api/auth/identity` 返回 302 到 Identity Center DEV 的 `/oauth/authorize`；`client_id=gambling-community-dev`、精确回调、PKCE S256、state、nonce 全部正确；旧直连 Google 端点返回 410；未携带浏览器 state 的回调返回 401。
- [最终开发 CI #44885336995](https://github.com/119shenhao/gambling/actions/runs/44885336995) 通过，含 TypeScript、本地数据库迁移和构建；[开发站只读健康 #44885337025](https://github.com/119shenhao/gambling/actions/runs/44885337025) 成功。
- 认证中心开发客户端单独 Secret 安装及 SHA-256 摘要校验成功 [#44885090134](https://github.com/119shenhao/identity-center/actions/runs/44885090134)；应用启用成功 [#44885210412](https://github.com/119shenhao/identity-center/actions/runs/44885210412)。论坛开发登录开关 true，生产 false。
- **剩余用户验收**：浏览器从 `https://dev-gambling-community.119shenhao.workers.dev/` 主动点击 Google 登录，观察是否回到论坛且显示已登录；在 Identity Center DEV 会话管理检查 `gambling-community-dev` 应用会话；测试退出、重新登录。该真人 Google OAuth 完整往返目前未自动执行、不能标记为通过。
- 认证中心生产与论坛生产的应用客户端、数据库、域名没有切换；Azure Translator 和 R2 公开缓存未启用。

## 2026-11-21 跳过 Identity Center 的提供商选择页（仅开发）

用户实际完成 Google 登录，但要求戒赌社区点击登录后不再显示 Identity Center 的中间选择页。认证中心 DEV 已支持 `gambling-community-dev` 专用、严格约束客户端+Issuer+回调的 `provider_hint=google`；保留中心 SSO 复用、PKCE、Nonce、State、一次性授权码及后端验签和会话处理。认证中心线上真实跳转 [#44886399265](https://github.com/119shenhao/identity-center/actions/runs/44886399265) 成功，未提示时原选择页不变。

本次新论坛 DEV `src/auth.ts` 仅在精确开发配置下传 `provider_hint=google`，不直接访问 Google OAuth，也不修改正式站。`dev-oauth-smoke.yml` 更新为验证论坛 → 身份中心 → Google 两次 HTTP 302 及证明 Cookie，全程不跟随到 Google 页面，不记录敏感查询参数。**仍需用户实际浏览器验收**。

## 2026-11-21 Google 直达自动验收已通过

- 开发中心 [在线 #44886399265](https://github.com/119shenhao/identity-center/actions/runs/44886399265)：`gambling-community-dev` 配合 `provider_hint=google`、固定回调时直接 302 到 Google，上游浏览器事务 Cookie 安全设置；未传参数的原选择页仍可用。
- 戒赌论坛 [完整在线 #44886496949](https://github.com/119shenhao/gambling/actions/runs/44886496949)：`/api/me` 的 `identityConfigured=true`，完整两段跳转 **论坛 → Identity Center DEV（不展示 HTML 页面）→ Google OAuth** 成功；回调缺少 state 拒绝和直连 Google 410 仍通过。
- [完整 CI #44886496923](https://github.com/119shenhao/gambling/actions/runs/44886496923) 通过（TypeScript、本地 D1 和构建）；仅 DEV 分支部署。正式站域名及 Identity Center 生产端未修改。
- 用户修改前实际完成 Google 登录；修改后需要用户再次从论坛点击 Google 登录，确认不会再出现中间选择页、成功返回论坛。若登录期间短暂显示 Identity Center URL 属于正常的 HTTP 302 中转，不应出现中间 HTML 页面。

## 2026-11-21 Azure Translator 接入准备与开发 CI

- 戒赌论坛 Azure 接口、D1 同版本译文缓存、语言识别和管理员额度页面来自既有脊椎论坛成熟方案，本次开发只接入独立 DEV 配置和安全预算。
- [开发提交 416f1bde3dd9f7c27ab6ea9b05cf5063a24e483b](https://github.com/119shenhao/gambling/commit/416f1bde3dd9f7c27ab6ea9b05cf5063a24e483b)：DEV Worker 的 `TRANSLATION_ENABLED=true`、`TRANSLATOR_REGION=eastus`、`TRANSLATOR_F0_VERIFIED_AT=2026-11-09T06:14:50Z`，每日 5,000、每月 50,000 字符；正式 Worker 仍关闭。此日期源自共享 Azure 资源在 Spine DEV 的既有 F0 核验配置，后续过期必须重新核验，不得伪造新的确认时间。
- 翻译硬上限 `AZURE_SITE_MAX_MONTHLY=50000`，管理员不能上调超过该值，月配额与滚动31天预算沿用原子 D1 预约机制。Spine 代码可上限 1.9m/月，两站组合最大 1.95m/月，只针对两站有效，不能当作 Azure 账户的实时计量或支出保证。
- 新增管理员翻译启停按钮、仅在开发且已验证 Azure Secret/F0 时才允许打开 D1 `settings.translation_enabled`；修正 Azure provider 状态返回 `translationEnabled`，避免按钮显示和实际 D1 状态不一致。
- [线上健康和 SSO 回归 #44888634541 / #44888634514](https://github.com/119shenhao/gambling/actions/runs/44888634541) 通过；[代码 CI #44888634510](https://github.com/119shenhao/gambling/actions/runs/44888634510) 通过。上述通过 **不等于** Azure 实际翻译成功。
- **尚未完成**：为新论坛 DEV 命名 Preview Worker 注入现有 F0 资源的 `TRANSLATOR_KEY` Secret，检查云端配置状态，确认新论坛管理权限、启用 D1 开关并进行一条测试贴英⇄中翻译、同版本缓存复用和真实 Azure 用量对账。新旧 Worker Secrets 不能通过 GitHub 读取或自动导出，用户不用将任何密钥发给 ChatGPT。
- R2 公开 JSON 仍禁用，生产 D1、生产 Worker 翻译开关均未更改。

## 2026-11-21 DEV Azure Key 验证与临时联调

- [线上 DEV Worker 密钥存在性检查 #44889584465](https://github.com/119shenhao/gambling/actions/runs/44889584465) 通过：`translationSetup.keyConfigured=true`、地区/旧 F0 核验/翻译结构正常；开发 D1 翻译开关仍关闭。
- 开发与生产使用同一个 Azure Key，但两套 D1 的预算不共享。因此将戒赌论坛每套环境月度硬上限降低到25,000；开发预设10,000、生产预设25,000；两者管理员最多分别提升到25,000。即使加上 Spine 的最多1.9m，理论上还留50k余量，**不包括 Spine Preview 或其他 Azure 消费者，必须由 Azure 账户真实用量总控**。
- 增加仅开发有效的一次性真实 Azure 翻译诊断 `POST /api/dev/azure-smoke`，只发送固定的英中两句，不涉及用户内容，在 D1 唯一键上防重并记录预算消耗；成功后删除测试入口。诊断尚未运行成功前不得声称 Key 已经过 Azure 验证。
- 生产环境只预置 `TRANSLATOR_REGION=eastus`、F0 既有验证日期、预算变量，`TRANSLATION_ENABLED=false` 不变，不更改生产 D1 或发布尚未验收的新站。


## 2026-11-21 · 每次主动 Google 登录都提供账号选择（仅 DEV）

按用户新要求，仅保留“使用 Google 登录”一个按钮；点击后要求 Google 显示可选旧账号或使用其他账号的界面，不能默默复用 Identity Center 中已有的 SSO 身份。DEV 的 `src/auth.ts` 在既有 PKCE/state/nonce 和精确回调上携带 `provider_hint=google&prompt=select_account`；注册/启用的 Google 网站均使用相同方式，正式论坛的 `IDENTITY_LOGIN_ENABLED=false` 保持不变。认证中心 DEV 配合新授权行为：已有 Center Cookie 也直接转 Google（上游 `prompt=select_account`）。不恢复旧的直接 Google OAuth 登录路由，不混用 Spine 用户或数据库，不改帖子/角色。生产须另外批准并验收。

## 2026-11-21 Cloudflare Preview Secret 丢失问题已定位（待用户重新绑定）

- 第一次 [DEV 真实 Azure 自动测试 #44889928443](https://github.com/119shenhao/gambling/actions/runs/44889928443) 返回 HTTP 503；D1 诊断 `azure_dev_smoke_20261121=not_started`、预算 0，**没有调用 Azure 产生字符费用**。
- [DEV Secret 验证 #44889584465](https://github.com/119shenhao/gambling/actions/runs/44889584465) 曾显示 `keyConfigured=true`；随后多个 DEV Cloudflare Preview 构建后，新版本返回 `keyConfigured=false`、`azureConfigurationReady=false`。[只读诊断日志 #44890037912](https://github.com/119shenhao/gambling/actions/runs/44890037912) 留存了对比。这说明 DEV 命名 Preview 的运行时已失去 Secret 绑定，**不是 Azure Key 已被证明无效**。
- Cloudflare 资料说明 Preview Base Secret 变更不会同步到已创建的命名 Preview；确实也存在历史上 Preview 重新部署后丢失 Secret 的已修复 SDK 缺陷（[Cloudflare 问题 #15942](https://github.com/cloudflare/workers-sdk/issues/15942)）。当前仓库 package-lock Wrangler 是 `4.158.0`，晚于修复版，因此不能仅据此认定遇到了同一个老 bug。需在最终代码部署后将 `TRANSLATOR_KEY` **绑定到已存在的 `dev` 命名 Preview 的最新部署**，不要只填写 Preview Base。Secret 明文不可读取或从 Prod 自动复制。
- 现在把 DEV 一次性实测路径改为：只有同一 Secret 完成英→中和中→英两次真实成功，才通过一个 D1 batch 设置 active provider Azure、每日5000、每月10000与 `settings.translation_enabled=true`，失败保持关闭。随后回归验证预算和页面译文缓存；生产开关保持关闭，待论坛正式版验收。

## 2026-11-21 Secret 持久化要求与自动监控

用户再次在 `dev` 命名 Preview 保存 Azure Key；重新运行开发站在线检查已确认 `translationSetup.keyConfigured=true`（[重新检查](https://github.com/119shenhao/gambling/actions/runs/44890627081)）。此轮新增发布后 `dev` Secret 持久化检查，并把不得覆盖 Cloudflare Secret/Variables/D1/R2 写入 `docs/CLOUDFLARE_SETUP.md`；生产仍不开放自动翻译。普通构建禁止对 Secret 执行 put/delete。发布监测会因真实在线键缺失失败，不会尝试恢复/暴露 Key。

## 2026-11-21 Azure 双语验证成功、启用 DEV 数据库翻译、拆除临时接口

- [真实 Azure EN→zh-Hans 与 zh-Hans→EN 成功 #44889928443](https://github.com/119shenhao/gambling/actions/runs/44889928443)：固定安全文本共预留39字符，未记录或暴露密钥。DEV D1 的原子预算更新后，一次性测试收据为 `pass`，provider=Azure，翻译每日5,000/月10,000，`settings.translation_enabled=true`。
- [数据库收据只读复核 #44890037912](https://github.com/119shenhao/gambling/actions/runs/44890037912)：`receipt=pass`，`budgetDayCharacters=39`、`budgetMonthCharacters=39`、providerBlocked=false。
- [DEV 线上配置再次复核 #44890627081](https://github.com/119shenhao/gambling/actions/runs/44890627081)：`workerEnabled=true`、`keyConfigured=true`、`translationReady=true`、`databaseEnabled=true`、`translationConfigured=true`，开发 D1 正常。
- [Cloudflare DEV 最终构建后 Secret 保留验收 #44891525065](https://github.com/119shenhao/gambling/actions/runs/44891525065)：Cloudflare build 完成后，Azure Key、开发 D1、Region、F0 标记及健康检查都正确。每次后续 DEV commit 的构建继续自动做这套 Secret 绑定验证；本次清理后的部署也必须通过。
- 成功后**永久删除**临时 `/api/dev/azure-smoke` 诊断接口及一次性 GitHub Actions，避免公开测试接口留在部署中；保留既有诊断日志和 D1 计费记录作为审计事实，不能将39字符测试当作真实帖子 UI/译文缓存端到端验收。
- 生产 `TRANSLATION_ENABLED=false` 仍然不变，且正式站尚未发布新论坛代码；不改动或导出生产密钥。

## 2026-11-21 论坛 UI / D1 缓存端到端验收

- [独立本地 D1 + 真 Worker HTTP API + 浏览器译文组件验收 #44892478870](https://github.com/119shenhao/gambling/actions/runs/44892478870)：全部 PASS。自动创建**仅本地测试数据库**的已发布帖子、列表摘要和回帖及 D1 翻译缓存，不在 Cloudflare DEV/PROD 产生人工帖子；按要求验证匿名缓存读取、再次请求不触发 Azure、原文语言不翻译、原文/译文界面切换、缓存加密解密、非法 locale 与旧版本拒绝，以及编辑原文后旧译文失效。开发环境此前真实 Azure Key 英中双向测试通过 #44889928443。
- 新增持续 `translation-local-e2e.yml`，源码/前端翻译代码修改时跑回归；本地测试脚本 `scripts/test-translation-local.mjs` 永远只使用 `wrangler.local.jsonc`（`APP_ENV=local`，假 D1 UUID）且不执行 `--remote`，所有固定文本和种子 SQL 在 `tests/fixtures/translation-local.sql`。
- 新增 `translation-dev-live.yml`，对当前部署执行只读内容和缓存查询、检查 Azure Secret/D1 启用状态；无原文上传 Azure，不额外扣除翻译额度，也不打印用户帖内容。正式站未发布，生产翻译保持关闭。

## 2026-11-21 管理员授权：已验证的统一身份认证中心 Owner（DEV + 生产预置）

用户要求其 Google 账号成为戒赌论坛开发、生产管理员。此前同一用户已经分别在 Identity Center DEV 和 PROD 完成了经过验证的首位 Owner 授权，**两个环境的中心 User ID 不相同**（真实 UUID 不在本公开项目文档重复披露）。

- `wrangler.jsonc` 新增非秘密 `ADMIN_CENTER_OWNER_SHA256`，DEV/PROD 分别保存与两套已验证 Owner 唯一对应的不同 SHA-256；不是 Google 邮箱或 sub，不能用于登录或伪造认证。
- `src/auth.ts` 仅在**有效的中心签名 JWT + 精确 Issuer、Client、Nonce 校验后**通过 `claims.sub` 触发匹配；`src/core.ts` 还会让已登录的旧会话在其下一次 API 请求时自动补授。授予前严格校验合法的环境/Issuer/Client、中心 UUID 摘要和本地 `auth_identities(provider='identity_center')` 既有绑定。匹配时幂等写入 `user_roles('admin')`，以及一次 `moderation_actions` 审计记录。其他账号、邮箱碰撞和旧 Google 直连均无法触发。
- **DEV** 当前 SSO 已启用，后续线上验收 `/api/me` 实际管理员角色（需要现有浏览器凭据，自动 CI 无法冒用用户 Cookie）；不要声称未检查远端 D1 时已经分配成功。
- **PROD** 目前 `119shenhao/gambling/main` 仍只有 README、无生产应用发布，Worker 正式论坛的 `IDENTITY_LOGIN_ENABLED=false`。本次仅在 `dev` 的未来生产配置预置匹配值，**没有修改、迁移、发布生产 D1 或 Worker**。未来正式发布并启用生产统一登录后，用户首次以正式 Identity Center Owner 登录会自动获得论坛 admin。不得声称目前生产已生效。
- 保留 Cloudflare Secrets、`keep_vars:true`、D1/R2 分离和全部已有站点功能。此功能只赋予已验证 Owner 一人管理员，不允许从用户提交的邮箱、昵称或账号 ID 自行授权。

## 2026-11-21 管理员角色实际授权：DEV 完成、生产预置

- 本轮用户明确要求 Google 账号为戒赌论坛 DEV/PROD 管理员。按 Identity Center 之前验证的两个环境 Owner ID 独立计算摘要，Forum DEV/PROD 对应 SHA-256 已写入 `dev/wrangler.jsonc`（不公开中心原始身份 ID、邮箱或 Google sub）。原统一认证中心验证过程（签名、issuer/audience/nonce）及 `identity_center` 用户映射不变。
- [权限回归 #44894045977](https://github.com/119shenhao/gambling/actions/runs/44894045977) PASS：本地隔离 D1 实测 Owner 旧会话自动领 admin、普通账号仍 member/拒绝管理接口、仅一次审计和幂等；未写生产。
- 为避免任何“权限等你下次登录才生效”的不确定性，使用仅限 Cloudflare **dev Preview** 的临时脚本对既有 `auth_identities(provider='identity_center')` 做**摘要匹配**；仅当恰好一个已验证 Owner、用户处于 active、D1 UUID/Issuer/Client 均严格匹配，才幂等插入 `user_roles(admin)` 并立即回读。没有匹配用户时构建必须失败，不准假报已授予。
- [Cloudflare Preview 强制回读构建 9b001975](https://github.com/119shenhao/gambling/commit/9b0019750d464ed4aba1c4f0b4c8531720406f9b) **success**；因为临时程序在构建阶段必须完成一次精确 OWNER 管理角色回读，否则构建报错，因此证实 **DEV D1 目标已验证 Owner 的 admin 角色存在**。生产 D1 未访问，其他用户未修改。
- 完成后**删除**临时授权脚本和构建调用，永久保留正式的签名 JWT + hashed Center Owner 角色匹配逻辑，之后不再运行 D1 强制初始化。Cloudflare Secret/D1/R2 严格隔离和构建后密钥守护继续启用。
- **生产仅预置代码配置，未完成真实授权**：仓库 `main` 目前只有 README，正式论坛尚未上线、生产 Identity Center 登录开关关闭。待用户单独确认正式发布并实际登录后，生产 Owner 通过相应摘要自动获得 admin，不跨库复制账号、不提前初始化生产管理员，也不得提前报告为已完成。

## 2026-11-21 最终状态：戒赌论坛生产管理员 + 统一 Google 登录正式上线

本节优先于上文“main 只有 README / 生产未部署 / 生产权限仅预置”的历史记录；那些描述是 2026-11-21 较早阶段的快照。

1. **生产 D1 已授权管理员**：使用 [生产初始化 44895241936](https://github.com/119shenhao/identity-center/actions/runs/44895241936) 对真实 `gambling-community-prod` 做 21 项迁移，将已验证的 Identity Center **生产 Owner** 精确绑定为唯一论坛管理员。再由 [44895483517](https://github.com/119shenhao/identity-center/actions/runs/44895483517) 远程只读校验，admin 记录恰好 1 个。未将 DEV 用户或角色复制到生产。
2. **生产 OAuth Secret 独立初始化并验证**：由只限 `main` Cloudflare Workers Build 的一次性脚本生成 48 字节随机凭证、写入生产 Worker `IDENTITY_CLIENT_SECRET`，论坛生产 D1 留 SHA-256 摘要和第二次验证回执；[回执只读检查 44897349517](https://github.com/119shenhao/identity-center/actions/runs/44897349517) 显示两个回执存在。一次性构建调用已从 `scripts/prepare-build.mjs` 移除，普通构建不得轮换或删除 Cloudflare Secret。
3. **Identity Center 生产客户端启用**：[激活 44897454960](https://github.com/119shenhao/identity-center/actions/runs/44897454960) 成功：核对两套生产 D1、Owner、forum admin、精确回调、密钥回执完全一致，写入唯一有效密钥摘要并启用 `gambling-community-prod`。独立于 `spine-community-prod`。
4. **正式站已上线**：认证中心 `main` [09f5d689](https://github.com/119shenhao/identity-center/commit/09f5d689eb7fab46106f19d838db546c4f88361d) 采用 DEV 已验证的 `prompt=select_account`，避免身份中心旧 SSO 会话绕过 Google 账号选择；论坛 `main` [98a7e376](https://github.com/119shenhao/gambling/commit/98a7e37671769913229e6e37de14623025fce1f6) 启用 `IDENTITY_LOGIN_ENABLED=true`，保留 `provider_hint=google`、签名校验、PKCE/Nonce/State 和精确回调。
5. **生产线上自动验收**：[GitHub Actions 44897628628](https://github.com/119shenhao/gambling/actions/runs/44897628628) 真实 HTTP PASS：正式域名/生产 D1 healthy、匿名 `/api/me` 的 `identityConfigured=true`、论坛 → 中心 → Google 两次 302、Google `prompt=select_account`、保护 Cookie、PKCE、Nonce、State、精确回调、旧直连 Google 410 和无状态回调 401。[完整代码 CI 44897628644](https://github.com/119shenhao/gambling/actions/runs/44897628644) 成功。
6. **绝对保留密钥与隔离规则**：`wrangler.jsonc.keep_vars=true`；开发/生产 D1、R2、Issuer 和机密客户端单独绑定。已有 `TRANSLATOR_KEY` 没有读取原文或手动修改，初次配置时校验了 Worker 上现存 Azure Secret 名称。**生产 `TRANSLATION_ENABLED=false` 仍保持关闭**，开发译文能力不受影响。内容采集/导入仍禁用。

**验收边界**：已确认公网 OAuth 协议跳转和管理员数据库映射；未持有用户 Google 登录浏览器的实际 Cookie，因此**不能代替本人完成生产 Google 授权回跳、在生产管理员 UI 中实际浏览的最终人工验收**。这不影响上述自动化通过和生产权限已存在的事实。

## 2026-11-21 最终人工验收：戒赌论坛生产管理员登录通过（用户确认）

- **用户实际验收反馈**：在上述生产 SSO 发布和自动化验收后，用户明确回复“可以了，测试通过了”，确认戒赌论坛**生产环境**使用其既有 Google 账号的登录及管理员使用场景已通过；此前开发环境管理员已由用户确认成功。
- 生产入口：`https://gambling.nbn369.com`；生产认证中心：`https://idcenter.nbn369.com`；认证客户端：`gambling-community-prod`。Google 登录仍经 Identity Center 跳转，不出现中间提供商选择页，主动登录走 Google 账号选择流程。
- 管理员授权对象仍为**此前核实的 Identity Center PROD Owner 对应的唯一论坛账号**，生产 D1 权限回读见 [44895483517](https://github.com/119shenhao/identity-center/actions/runs/44895483517)，独立认证客户端启用见 [44897454960](https://github.com/119shenhao/identity-center/actions/runs/44897454960)，最后部署后的公网在线回归见 [44897775423](https://github.com/119shenhao/gambling/actions/runs/44897775423)。
- **结论：正式站登录及管理员访问已获用户本人验收通过，本次生产认证和管理员授权任务结项。** 这是用户浏览器测试的反馈，不能冒充后台抓取的浏览器日志或逐条生产 D1 审计；独立的自动化证据仍按前述 Actions 记录。
- 本次仅更新文档：未重新发布 Worker、未修改身份或论坛 D1、未轮换 Google / `IDENTITY_CLIENT_SECRET` / `TRANSLATOR_KEY`，未改变生产翻译开关、定时任务或开发/生产隔离。后续集成与发布应复用已验证路径，避免重新引入中间选择页、直连 Google 登录或构建覆盖 Secret。

## 2026-11-22 生产 Azure Translator 开启与预算（待线上验收）

用户授权：**仅戒赌论坛生产环境**启用 Azure Translator，日额度 200,000 字符、月额度 1,800,000 字符。DEV 继续保持日 5,000/月 10,000 及月硬上限 25,000。生产月硬上限按授权提高至 1,800,000；原有 D1 日/月/滚动31天预约计数保留，不重置任何历史用量。

为避免覆盖先前 Cloudflare Secret，保持 `keep_vars:true`，不读取、不重新写入 `TRANSLATOR_KEY`。生产 `TRANSLATION_ENABLED=true` 由 `main/wrangler.jsonc` 提供；正式 D1 设置通过只在 Cloudflare `WORKERS_CI=1` 且 `WORKERS_CI_BRANCH=main` 可运行的一次性脚本设置。脚本核对 Worker、正式与预览 D1 UUID、F0 在31天内的既有验证标记、生产 Worker 已存在的 Secret 名称以及翻译迁移；使用一条原子 SQL 写入 `translation_active_provider=azure`、`translation_azure_daily_limit=200000`、`translation_azure_monthly_limit=1800000`、`translation_enabled=true` 和一次性回执。成功后二次构建发现回执则**只读跳过**，以免重新开启管理员日后手动暂停的翻译。部署和线上 health 成功才可视为实际生效，单纯提交 Git 不代表远端启用成功。部署验收后应移除一次性构建调用。

**共享 Azure F0 额度警告**：官方 F0 免费层每月 2,000,000 字符。生产戒赌论坛的 1,800,000 是**本站上限**，不是跨论坛预留额度；颈椎腰椎论坛及两套开发环境使用相同的 Azure F0 资源而各有自己的 D1 计数。几套限额加起来可能超过 F0 账户额度；超出后 Azure 可能停止翻译，需要在 Azure 门户核对资源层总用量。不能将这些站点本地限额误称为 Azure 层总控。

### 2026-11-22 生产 Azure 开关与配额真实发布验收（已通过）

- 按用户授权，通过 [PR #5](https://github.com/119shenhao/gambling/pull/5) 将生产默认额度改为**每日200,000 / 每月1,800,000字符**，生产专用硬上限1,800,000；DEV 原额度与硬上限不变。
- [PR CI #45005880894](https://github.com/119shenhao/gambling/actions/runs/45005880894) 全部通过；正式 main 合并提交 `d13796786055cb3b810dba459ef652f1416ea241` 后 [生产 CI #45005940624](https://github.com/119shenhao/gambling/actions/runs/45005940624) 成功。
- [生产线上只读自动验收 #45005940608](https://github.com/119shenhao/gambling/actions/runs/45005940608) **success**：`https://gambling.nbn369.com/api/health` 的 `environment=production`、D1 Ready、`translationConfigured=true`，同时正式 Google SSO 跳转保持正确。受控生产构建在部署前检查已有 Azure Worker Secret、生产/开发 UUID 隔离、翻译迁移和 F0 验证标记；对生产 D1 的配额、开关及回执做原子写入和二次回读。**没有轮换或暴露 Secret，也没有动 Spine 或 DEV D1。**
- 线上成功后已从 `scripts/prepare-build.mjs` 删除一次性初始化调用；普通 Cloudflare 构建不再重写翻译 D1 配额或重新打开管理员手动暂停的翻译。保留一次性脚本作为不自动执行的审计记录。
- 验收范围是生产配置、数据库开关及线上 readiness；本轮未用真实用户帖主动触发 Azure 新翻译、未取得 Azure Portal 的资源级用量，因此不把该在线检查冒充跨站配额总控或真实支付/用量对账。用户可在生产管理页面查看额度并按需要暂停。


## 2026-11-22 用户批准 Casino UI 生产发布（单独 UI 发布分支）

用户明确批准把已经在 dev 验收的戒赌社区「酒红色菱形+左右黑红渐变+深绿色阅读卡片+金色3号动感骰子+移动导航及发帖按钮」发布到正式站。本次**不将整个 dev 合并 main**：GitHub main 与 dev 已分叉并分别包含生产和采集/开发更改，因此使用从 main 当前生产提交创建的独立 `release/casino-ui-20261122` 分支，只移植经过确认的前端 UI 文件：

- `public/styles.css`、`public/index.html`、`public/app.js`（dev 与 main 的 app.js 差异仅包括手机端管理入口布局和 feed 标题 H1）、`public/reading-preferences.js`（阅读主题名称和新主题对应）。
- `public/casino-diamond-tile.svg`：与 `crime-life-simulator-docs` 大厅原始 `91×103` 菱形 SVG 完全相同；背景渐变来自赌场 `styles.css`，采取论坛静态平铺与左右暗角。
- `public/dynamic-dice-option3-complete.svg`：用户最终确认、外圈金边完整的第三号动感骰子。

CI 额外校验 UI 纹理、骰子、暖色阅读主题，并断言生产 `IDENTITY_LOGIN_ENABLED=true`、`keep_vars=true`、翻译日上限20万字/月上限180万字、生产和开发 D1 独立。**不改变 `src/`、`wrangler.jsonc`、`migrations/`、`.github/`、`scripts/` 或数据库内容、账号、Secrets、采集/同步任务。** 使用 GitHub PR 合并到 main 后依赖现有 Cloudflare main 自动构建，检查生产在线 readiness 与静态资源；不会自动迁移、导入或删除帖文。

发布状态需要依据实际 GitHub PR、CI、Cloudflare Worker Build 和生产线上验证进一步更新；CI 通过本身不证明最终实机无缓存。


## 2026-11-22 戒赌论坛原文语言修复：生产验收完成（优先于前述旧待验收记录）

用户明确授权只处理戒赌论坛，开发→生产同步继续每12小时自动执行，不修改 Spine、OAuth、D1结构、密钥或帖子原文。

- 原因：V2EX 大帖入库保存了 DEV `zh-CN`，旧版长帖流程没有同步保存当前版本语言凭据；旧同步器因此将已识别语言静默改为 `und`。已在 DEV 修复所有导入路径（普通/长帖/待审核）语言与验证记录的同 D1 batch 保存。新的同步代码固定在 `09df153ce9fdc57b435adf92b2aceeea393f3678`，只核对语言标记、对应版本和方法，缺失或冲突报错，不执行语言识别模型，不降级已识别语言。
- 一次性历史修复 [Identity Center Actions #45024860737](https://github.com/119shenhao/identity-center/actions/runs/45024860737) **success**：DEV 补齐并读回863条证据；PROD 修改并验证6篇原帖、857条回复的错误 `und`；包括 V2EX 主题 `5aae46c6-56d8-468d-8d24-76bc689f09d2` 的 `zh-CN`。源文、回复树、作者、时间及同步回执未重导、未改变。
- 用户手动采集 [#45025631325](https://github.com/119shenhao/gambling/actions/runs/45025631325) **success**：新增2篇/5回复、errors=0；随后手动触发新的受保护同步 [#45026829285](https://github.com/119shenhao/identity-center/actions/runs/45026829285) **success**，日志 dry-run `examined=2,new=2,comments=5`；apply `new=2,comments=5,marked=2`；下一轮 `examined=0`，最终 `examined=0`。新版生产复制与源回执实际验收通过。
- 正式站在线检查 [#45027269679](https://github.com/119shenhao/gambling/actions/runs/45027269679) **success**：正式 Worker `GET /api/health` 返回版本 `0.5.1-language-proof-atomic.20261122`、数据库 ready，正式 `GET /api/topics/5aae46c6-56d8-468d-8d24-76bc689f09d2` 返回原文 `zh-CN`；SSO 和 Azure 设置检查正常。相应可复查报告 `docs/GAMBLING_PROD_LANGUAGE_LIVE_LATEST.json`。
- 剩余142条历史 `und` 已通过受保护只读检查 [#45026992693](https://github.com/119shenhao/identity-center/actions/runs/45026992693) 全量确认：DEV 原始 `source_lang` 也是 `und` 的回复142条，**不是同步把已识别的语言降级**；DEV 来源缺失、DEV已识别而验证缺失、生产内容不一致、生产验证冲突均为0。长度分布：≤8字符19、9–30字符58、>30字符65。由于没有经过可靠语言判定，严格保留这142条 `und`；不可一键设为中文或英文。若以后独立改善原文识别器，应在DEV逐条确认证据后走明确批准的历史元数据更新，不能在同步时猜测。
- 受保护执行器 [`identity-center`](https://github.com/119shenhao/identity-center/blob/main/docs/GAMBLING_CONTENT_SYNC_EXECUTOR.md) 和 ChatGPT 每12小时自动同步任务均使用固定 SHA `09df153ce9fdc57b435adf92b2aceeea393f3678`，不新建 GitHub cron、不重复同步已有回执的帖子。


## 2026-11-22 戒赌论坛原文语言同步问题最终结项（优先于本文件上方旧状态）

**本节是最新真实执行结果；上文“固定旧 SHA”“生产未验收”“历史 und 尚未修复”等均为当时快照，不再代表现状。只涉及戒赌论坛，不涉及 spine-community。**

- **根因已修复：** 长帖原文语言标记和内容版本对应的验证记录在 DEV 一并保存；正常采集、导入、回复和待审核内容也写入识别凭据。生产同步不调用语言识别器，只核对 DEV `source_lang`、`source_lang_mode`、内容版本和 `content_language_verifications`。不一致或缺失时明确失败，**不会悄悄把已识别出的 `zh-CN`、`en` 等降为 `und`**。
- **受保护同步执行器已升级：** `119shenhao/identity-center/main/.github/workflows/gambling-content-sync-protected.yml` 和请求文件固定已核对的代码提交 `09df153ce9fdc57b435adf92b2aceeea393f3678`。ChatGPT 自动任务“戒赌论坛同步生产帖子”仍启用，**每 12 小时一次**，不新建 GitHub Actions schedule，不需要手动 Run。
- **新版本实际同步完成：** [Identity Center Actions #45026829285](https://github.com/119shenhao/identity-center/actions/runs/45026829285) 日志显示 preflight `examined=2,new=2,comments=5`；正式 `new=2,existing=0,comments=5,marked=2`，后续 `examined=0`，恢复点及全部步骤通过；这两篇来自用户刚触发的 [DEV 采集 #45025631325](https://github.com/119shenhao/gambling/actions/runs/45025631325)。用户亲自检查开发/生产站，确认帖子和回复一致。
- **真实生产部署已验收：** [Gambling production live #45027269679](https://github.com/119shenhao/gambling/actions/runs/45027269679) 为 success，真实 HTTP 返回生产 Worker 版本 `0.5.1-language-proof-atomic.20261122`，生产 D1 ready，V2EX `5aae46c6-56d8-468d-8d24-76bc689f09d2` 原文语言 `zh-CN`，同时检查 Google 统一登录跳转及 Azure 翻译配置。回执 `docs/GAMBLING_PROD_LANGUAGE_LIVE_LATEST.json`。注意这验证的是生产实际部署/接口，不是所有用户设备浏览器的无缓存渲染。
- **历史错误已修正：** [生产元数据修复 #45024860737](https://github.com/119shenhao/identity-center/actions/runs/45024860737) 核实生产恢复点后，在 DEV 补齐并回读 863 条语言凭据，生产修复 6 篇主帖、857 条回复（总 863）并核验；不重导正文、作者、评论树、同步回执。
- **剩余 142 条 `und` 已核实归因并安全结案：** [只读复查 #45026992693](https://github.com/119shenhao/identity-center/actions/runs/45026992693) 明确 `prod_und_topics=0`、`prod_und_comments=142`、`dev_source_still_und=142`，DEV 原文未识别，并非同步时丢失语言或验证记录；`dev_source_missing=0`、`dev_source_nonund_unverified=0`。其中正文长度 ≤8 字符19条、9～30字符58条、>30字符65条。没有可信的语言证据，按用户规则保留 `und`，不凭猜测统一改为英文或中文；未来如有可靠人工确认，可按单条人工审核流程处理，此不构成当前同步缺陷或未完成部署。
- **本次任务结果：** 代码修复、受保护固定版本升级、实库历史修复、新版生产同步真实演练、生产线上部署检查均已闭环；自动同步保留原计划。不可将历史 142 条真实 `und` 重新描述成生产同步错误，亦不可绕过语言证据检查。


## 2026-11-22 戒赌论坛整套功能版本发布：候选构建和正式验收

- 用户确认本次发布目标：开发环境已经完成的**全部适用于生产的功能**（包含此前验收的赌场 UI、金色“发帖”、黑桃透明底、登录弹窗焦点修复和八语言文案）应进入 PROD；DEV 与 PROD 共用业务程序，但各自保存配置、Secret、D1、R2、身份认证客户端及运行状态。
- 基线：生产 `main` 的正式 Worker、Google 身份认证和 Azure 已上线验证，DEV/main 分叉且不允许直接用 DEV 的生产配置覆盖 main。正式环境保持 `IDENTITY_LOGIN_ENABLED=true`、`TRANSLATION_ENABLED=true`、`TRANSLATION_DAILY_LIMIT=200000`、`TRANSLATION_MONTHLY_LIMIT=1800000`、`keep_vars=true`；生产独有 `src/admin.ts`、`src/translation.ts`、`public/translation-admin.js`、`scripts/prepare-build.mjs` 保留；开发采集接口只允许 `APP_ENV=preview`，生产 `IMPORT_ENABLED=false`、`COLLECT_ENABLED=false`。
- 发布保留原生产数据与权限：不迁移用户、帖子、评论和回执；不调用内容同步任务；不更改生产 D1/R2 UUID、Secret 明文、Cloudflare 控制台配置或 Identity Center；21 个正式 `migrations/v1` 文件在 DEV/main 内容一致，故本版本无需新增生产数据库迁移。
- 新版代码预期健康版本 `0.5.2-community-parity.20261122`。生产只读检查包括版本、D1 Ready、原文语言、SSO 账号选择、Azure、翻译额度和公开页面；Cloudflare 构建/密钥保留及 UI 验收须以实际在线结果判定。
- 本段首先纳入发布候选分支；**发布前**不表示已经部署。正式结果以合并 PR、生产 Actions、Cloudflare 实际运行及验收链接补录，失败时停止而非覆盖原生产数据库。

## 2026-11-24 R2/CDN production activation candidate (DRAFT; NOT YET DEPLOYED)

- User configured isolated DEV/PROD R2 custom domains, CORS, CDN JSON Cache Rule and purported purge-token bindings.
- Live read-only DNS, TLS, CORS, Worker health: both domains resolved; DEV purgeConfigured=true with projection READY, PROD code still has projection OFF.
- Actual DEV bounded on-demand: feed first CDN 404 -> Worker fallback 20 topics -> R2 generated CDN 200 -> CF-Cache-Status HIT with 60-second HTTP header; topic detail also verified R2 JSON/200/HIT. No Azure translation was generated. Logs: https://github.com/119shenhao/gambling/actions/runs/45307990746 and https://github.com/119shenhao/gambling/actions/runs/45308109212 .
- Critical **security blocker**: user's Cloudflare screenshot shows `CDN_PURGE_API_TOKEN` stored as plain visible **Variable**, not **Secret**, with token value exposed. Revoke leaked token, issue a new zone-scoped Cache Purge token, save as Secret in **both** named DEV Preview and PROD before release. Do not paste or log the token. `tokenConfigured` in /api/health is not proof of Secret type.
- This candidate stages PROD/Preview independent CDN flags and source-controlled 60-second headers, retains PROD OAuth/Azure daily 200000/monthly 180000, D1/R2, keep_vars, disables PROD collect/import; no schema migrations or content sync.
- Keep PR as DRAFT until secret rotation, production purge readiness, CI and DEV content invalidation/translation checks. Deploy only after gates pass, then validate actual production CDN, data protection and Google/Azure.

## 2026-11-24 R2 浏览器端无法加载：CSP 修复与真实 Chrome 验收

- 问题证据：已登录用户在 DEV 打开 `/topic/1fa8a5ba-76d2-4c18-854e-fd35f591c075`，Chrome Network 筛选 `gambling-data-dev` 为零；虽然 D1→R2 及 CDN HTTP 已通，但 SSR HTML 的 `src/seo.ts` 仍写死 CSP `connect-src 'self'`，导致跨域 R2 JSON 被浏览器禁止，前端静默回退 `/api/topics/...`，原先只读 Node 探针无法发现。
- 修复：SSR `pageHeaders` 按 `APP_ENV` 精确增加 CSP `connect-src 'self' https://gambling-data-dev.nbn369.com` (DEV) 或 `connect-src 'self' https://gambling-data.nbn369.com` (PROD)，不开放通配域名、不改变 `script-src 'self'`、`object-src 'none'`、`frame-ancestors 'none'`；新增静态回归测试。
- **真实浏览器验证通过**：GitHub Actions headless Chrome 从 DEV 打开该帖子，检查实时 SSR CSP，真正产生 `https://gambling-data-dev.nbn369.com/topics/1fa8a5ba-76d2-4c18-854e-fd35f591c075/detail.json` 请求且 HTTP 200，CSP 拦截报错 0；页面显示 Del Miles。日志 https://github.com/119shenhao/gambling/actions/runs/45311774093 。
- 验证使用**未登录 Chrome**；已登录用户的 `/api/public-content/viewer` 权限/点赞/收藏核对仍需另行验证。不要把匿名成功当作登录态全部通过。
- 同步修复到 R2 生产激活草稿 PR #8（尚未合并），保证将来 PROD 启用时允许各自 CDN；不修改 Cloudflare Secret/D1 数据、不启动采集同步；生产发布仍受 Secret 轮换及其余验收门槛限制。

## 2026-11-24 长 TTL 用户方案已进入 R2 生产发布候选（仍为 Draft，不能直接部署）

- 用户确认：既然已经有特定 URL CDN Purge 权限，论坛内容无需全部缓存 60 秒。候选更新为 feed 86400s（1 天）、topic detail/comments 604800s（7 天）、独立译文 2592000s（30 天）；删除、隐藏、失效 Tombstone 为 `no-store`。
- 更新 Cloudflare R2 `httpMetadata.cacheControl` 与自定义 `cachePolicy`，保持 R2 对象写入后 Purge 成功才确认处理完成的队列流程；代码及静态回归已准备，GitHub CI 待/已独立验收，Cloudflare 生产未启用。
- 警示：异步重建与 CDN 清理不等于数据库一写就全球零延迟生效。此前生产 Token 曾明文显示；用户已将 DEV Token 改为 Secret，尚未取得生产 Secret 轮换完成的可靠证据。尤其高优先级更新使用按前缀清理，Cloudflare Free 每分钟 5 次请求限速；失败最多重试 8 次后可能进入待干预状态，需要监控、告警和修改/删除后的端到端验证。
- 现有 R2 JSON 元数据不会因 GitHub 代码发布自动变为长 TTL；避免 D1 超限，不要无界批量重写历史对象。必须用少量指定帖子验证新长 TTL 与 Purge 失效后，才能宣布生产缓存策略生效。


## 2026-11-24 Gambling Stories 多语言站名生产发布

- 用户已验收 DEV 手机显示并明确批准生产发布；DEV CI #45356380979、在线 smoke #45356380874 均通过。仅移植站名、UI 顶栏、SEO/分享品牌、配套检查及文档，不合并整个 DEV、不改变生产配置、数据库、R2、身份中心或同步任务。正式上线以 Cloudflare 构建与实际 HTTP 验证为准。


## 2026-11-27 Beijing content statistics production release (owner approved)
- Scoped production release from current main, retaining all production bindings, Secrets, translation budgets, R2/CDN, sync workflow, and source timestamps. The collector recovery remains DEV-only by design; production import and collection stay disabled.
- Add approved migration 0020 via the protected production D1 executor, checking recovery point and exact aggregate parity. Worker and admin keep explicit UTC fallback until all three new triggers and aggregate table are available. Traffic stays UTC; content calendar is Asia/Shanghai. No source content rewrite or production sync triggered by this release.
- Deployment success requires migration and actual HTTP/frontend acceptance in gambling-beijing-stats-release.yml, not merely a source commit or local CI.

## 2026-11-27 用户取消北京时间统计（生产修复）
- 恢复完整原 UTC 统计表，删除额外读查询和后台 schema 查询，0021 停用重复写入触发器。原 UTC 汇总及原始数据不变；旧派生表暂留为不读不写的静态快照，保证滚动部署安全。
- 仅统计范围，保留采集修复、生产配置、登录、翻译、缓存及同步。生产验收见 gambling-beijing-stats-release.yml 最新运行；提交不等于验收成功。


## 2026-12-03 用户批准 D1 写入优化生产发布
- 精确移植 DEV c0f6fe2b19cfbedebcbdf432d021c0c988e0c09c 的翻译预检查、摘要单次 UPSERT、0022 新主题投影失效合并及两项回归测试；保留 production 的独立 Azure 上限、D1/R2、OAuth、UTC 统计和采集禁用状态。
- 生产健康接口增加独立 d1WriteOptimization=20261203-v1 标识。新的一次性、无 cron 的 gambling-d1-write-release.yml 在已批准生产环境中核对精确数据库及恢复点，单独应用 0022 并回读完整触发器，之后验证真正部署的版本和原有公开接口。不改内容同步或采集任务，不回填历史内容。实际成功状态以工作流为准，实际 D1 节省需观察账户计量。


## 2026-12-17 Android WebView 多语言文章加载修复（生产）
- 用户明确批准 DEV 与 PROD 修复。仅移植 DEV d9dd2c06f7ce3558d4c11abda9b914cf68280f50 的前端兼容修复和测试，不合并其他开发改动。DEV 翻译 UI 自动化测试 #49986090628 的浏览器测试步骤已成功。
- 兼容缺少 AbortSignal.timeout 的旧 WebView，翻译缓存检查不再阻塞原文首屏，异常保留原文；R2 与翻译缓存、预算管理和采集同步不变。八语言及 CDN 异常回归纳入 CI 与构建门禁。不执行 D1/R2 数据迁移或重建；线上部署和实际设备验收以真实回执为准。


### 2026-12-17 翻译显示回归修复
- 实际页面绑定误将节点集合选择改为单节点，异常被兜底吞掉，导致原文可读但缓存译文及自动翻译没有正常渲染。恢复 querySelectorAll 并明确转成数组，保留旧 WebView 超时兼容和原文兜底。
- 新增真实 app 绑定函数回归：多条缓存译文与未缓存可见帖子均须完成渲染，缓存命中不重复发起翻译。开发测试已通过，生产部署及真机复测以实际结果为准。
