# Joueurs Info Service candidate — 2026-12-02

User explicitly confirmed full-text reuse authorization for the French Joueurs Info Service forum and requested integration. The agreement itself was not independently inspected. Scope: same DEV-only import and existing synchronization as DE/JP, no production writes.

Read-only browser inspection confirms player board, 82 listing pages, two single-page sample threads (6 and 2 replies), plus an actively changing long thread with offset-based reply pagination. Initial structural probe checks live HTML, full reply count, strict pagination, contact protection and existing draft validation. It emits metadata only. Selector boundaries must be verified against real runner output before enabling the registry. No registry or collector request changes in this commit. After passing, integrate adapter, verify through existing collector, import two valid topics to DEV only and verify readback. No changes to production sync.

## User-approved integration

Run 46820885336 passed: three threads, 69 replies, long thread seven pages with all 61 replies. User explicitly approved integration. Reuse the existing collector, with long thread first and short thread second, and a verified backup candidate. First DEV import and full readback pending. No production changes or sync trigger.
