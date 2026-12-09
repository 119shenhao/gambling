# 项目入口 — Gambling Community

1. docs/REQUIREMENTS.md — 已确认命名、多语言立场和功能。
2. docs/PROJECT_STATUS.md — 真实完成情况和阻塞。
3. AGENTS.md — 开发与安全纪律。
4. src/、public/、migrations/v1/、wrangler*.jsonc — 当前代码。

仓库 `119shenhao/gambling`；预定域名 `https://gambling.nbn369.com`；开发分支 `dev`，主分支 `main`。

凡涉及独立数据库、OAuth 和发布，先与原 `119shenhao/spine-community` 完全隔离；再按照 Identity Center `docs/NEW_APP_INTEGRATION_GUIDE.md` 进行开发环境对接和验收。

## Casino Android dev

The dedicated embedded entry is `/embed/casino`. The native Google and forum session contract is maintained in [Identity Center](https://github.com/119shenhao/identity-center/blob/dev/docs/CASINO_ANDROID_NATIVE_AUTH.md). The preview-only feature flag requires migration `0101_casino_embedded_auth.sql`.
