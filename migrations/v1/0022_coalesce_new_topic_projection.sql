-- Coalesce repeated invalidations only before a topic has ever been published
-- to R2 and before any publisher can have reserved a key. No public cache
-- can be stale in this state. Preserve versions for feeds, leased work,
-- prior publications, retries, and elevated-priority withdrawals.
DROP TRIGGER public_projection_invalidate_write;
CREATE TRIGGER public_projection_invalidate_write INSTEAD OF INSERT ON public_projection_invalidate
BEGIN
  INSERT INTO public_projection(scope,target,priority,due_at)
  VALUES(NEW.scope,NEW.target,NEW.priority,unixepoch()+CASE WHEN NEW.priority=0 THEN 120 ELSE 0 END)
  ON CONFLICT(scope,target) DO UPDATE SET
    version=version+1, next_object=1, updated_at=unixepoch(),
    state=CASE WHEN state='dead' AND excluded.priority<=priority THEN 'dead' ELSE 'pending' END,
    priority=CASE WHEN state IN ('pending','dead') THEN max(priority,excluded.priority) ELSE excluded.priority END,
    due_at=CASE WHEN state IN ('pending','dead') AND attempts>0 AND excluded.priority<=priority THEN due_at
      WHEN state='pending' THEN min(due_at,excluded.due_at) ELSE excluded.due_at END,
    attempts=CASE WHEN state IN ('pending','dead') AND excluded.priority<=priority THEN attempts ELSE 0 END
  WHERE NOT (
    public_projection.scope='topic' AND public_projection.state='pending'
    AND public_projection.published_version=0 AND public_projection.last_object=0
    AND public_projection.next_object=1 AND public_projection.lease IS NULL
    AND public_projection.lease_until=0 AND public_projection.attempts=0
    AND public_projection.last_error IS NULL
    AND public_projection.priority=1 AND excluded.priority=1
    AND public_projection.due_at<=excluded.due_at
    AND NOT EXISTS (SELECT 1 FROM public_projection_demand d
      WHERE d.scope=public_projection.scope AND d.target=public_projection.target AND d.reserved=1)
  );
END;
