# DE / JP candidate acceptance status (2026-12-02)

User confirmed in conversation that full-text reuse permission has been obtained for Forum Glücksspielsucht (Germany) and GAFA (Japan). This records the user's confirmation, not an independently reviewed agreement.

Prior run 46818824104: DE discovered 20, one 19-page thread with 274 replies succeeded; another rejected at post parsing. JP discovered four stories; two structurally parsed (1425 and 994 characters).

The new adapters remain outside the source registry until the integrated read-only acceptance run passes. The probe uses the same parser dispatch, cleanup and validation as the existing DEV collector. Two distinct valid samples per source, including a multipage DE thread, are required. Individual incomplete/empty/private threads must be rejected whole, never partly imported. Existing 500-reply cap applies; no silent truncation.

After live acceptance: explicitly enable the two sources for an isolated existing DEV-only collector request (two new items per site), verify receipt and complete readback, then retain as formal sources if verified. Do not write to production or alter the production synchronization process. No new production workflow.
