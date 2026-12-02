# DE / JP candidate acceptance status (2026-12-02)

User confirmed in conversation that full-text reuse permission has been obtained for Forum Glücksspielsucht (Germany) and GAFA (Japan). This records the user's confirmation, not an independently reviewed agreement.

Prior run 46818824104: DE discovered 20, one 19-page thread with 274 replies succeeded; another rejected at post parsing. JP discovered four stories; two structurally parsed (1425 and 994 characters).

The new adapters remain outside the source registry until the integrated read-only acceptance run passes. The probe uses the same parser dispatch, cleanup and validation as the existing DEV collector. Two distinct valid samples per source, including a multipage DE thread, are required. Individual incomplete/empty/private threads must be rejected whole, never partly imported. Existing 500-reply cap applies; no silent truncation.

After live acceptance: explicitly enable the two sources for an isolated existing DEV-only collector request (two new items per site), verify receipt and complete readback, then retain as formal sources if verified. Do not write to production or alter the production synchronization process. No new production workflow.

## Approved integration — 2026-12-02

Run 46819589922 succeeded: DE 3 accepted topics, 329 replies total, 19/4/1 pages; two rejected (private contact and empty reply after link cleanup). JP all four stories accepted. User explicitly approved integration after seeing these results. Registry enabled both; first isolated DEV collect request targets two posts per source using verified samples. Actual DEV receipts and full readback are pending. Existing production sync unchanged. If acceptance fails, investigate or disable the affected source; never count unverified writes as successful.
