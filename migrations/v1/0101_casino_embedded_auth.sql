ALTER TABLE user_sessions ADD COLUMN session_kind TEXT NOT NULL DEFAULT 'web'
  CHECK (session_kind IN ('web','casino_embed'));

ALTER TABLE user_sessions ADD COLUMN embed_context_hash TEXT;
CREATE INDEX idx_user_sessions_embed_context ON user_sessions(embed_context_hash)
  WHERE embed_context_hash IS NOT NULL;

CREATE TABLE casino_embed_contexts (
  browser_hash TEXT PRIMARY KEY,
  expires_at INTEGER NOT NULL
);
CREATE INDEX idx_casino_embed_context_expiry ON casino_embed_contexts(expires_at);

CREATE TABLE casino_login_transactions (
  id TEXT PRIMARY KEY,
  browser_hash TEXT NOT NULL,
  expires_at INTEGER NOT NULL
);
CREATE INDEX idx_casino_login_tx_expiry ON casino_login_transactions(expires_at);
