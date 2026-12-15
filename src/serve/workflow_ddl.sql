-- Lakebase (Postgres) workflow schema for issuer-update reviews (D-043). Idempotent; applied by sync_lakebase.py.
-- One row per ticker x fiscal_quarter. Machine-owned columns are refreshed from gold; human-owned columns
-- are written only by the app. A trigger writes one review_events row per changed field.

CREATE SCHEMA IF NOT EXISTS workflow;

CREATE TABLE IF NOT EXISTS workflow.update_reviews (
  ticker                text NOT NULL,
  fiscal_quarter        text NOT NULL,
  -- machine-owned (refreshed from gold on every sync)
  issuer_name           text,
  sector                text,
  report_date           date,
  queue_rank            int,
  queue_score           numeric(8,1),
  rule_score            numeric(8,1),
  score_drivers         text[],
  tone                  text,
  tone_quote            text,
  draft_json            jsonb,
  draft_prompt_version  text,
  draft_model           text,
  draft_generated_at    timestamptz,
  machine_refreshed_at  timestamptz,
  -- set once on insert
  draft_ready_at        timestamptz,
  -- human-owned (never touched by the sync)
  status                text NOT NULL DEFAULT 'new',
  owner_role            text,
  analyst_notes         text,
  edited_text           text,
  due_at                timestamptz,
  first_edit_at         timestamptz,
  approved_at           timestamptz,
  approved_by           text,
  CONSTRAINT update_reviews_key UNIQUE (ticker, fiscal_quarter),
  CONSTRAINT update_reviews_status CHECK (status IN ('new', 'in_review', 'changes_requested', 'approved')),
  CONSTRAINT update_reviews_approval_recorded CHECK (status <> 'approved' OR (approved_at IS NOT NULL AND approved_by IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS workflow.review_events (
  event_id        bigserial PRIMARY KEY,
  ticker          text NOT NULL,
  fiscal_quarter  text NOT NULL,
  event_type      text NOT NULL CHECK (event_type IN ('created', 'machine_refresh', 'status_change', 'edit', 'note')),
  field           text,
  old_value       text,
  new_value       text,
  actor           text NOT NULL,
  at              timestamptz NOT NULL DEFAULT now()
);

-- first_edit_at is stamped by the database the first time the analyst edits the text
CREATE OR REPLACE FUNCTION workflow.stamp_first_edit() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.edited_text IS DISTINCT FROM OLD.edited_text AND OLD.first_edit_at IS NULL THEN
    NEW.first_edit_at := now();
  END IF;
  RETURN NEW;
END $$;

-- one history row per changed field; actor comes from SET LOCAL app.actor (the sync or the app), else the DB user
CREATE OR REPLACE FUNCTION workflow.log_review_change() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  f text;
  who text := coalesce(nullif(current_setting('app.actor', true), ''), session_user);
  human_fields text[] := ARRAY['status', 'owner_role', 'analyst_notes', 'edited_text', 'due_at', 'approved_at', 'approved_by'];
  machine_fields text[] := ARRAY['queue_rank', 'tone', 'draft_prompt_version', 'draft_generated_at'];
BEGIN
  IF TG_OP = 'INSERT' THEN
    INSERT INTO workflow.review_events (ticker, fiscal_quarter, event_type, actor)
    VALUES (NEW.ticker, NEW.fiscal_quarter, 'created', who);
    RETURN NEW;
  END IF;
  FOREACH f IN ARRAY human_fields || machine_fields LOOP
    IF (to_jsonb(OLD) ->> f) IS DISTINCT FROM (to_jsonb(NEW) ->> f) THEN
      INSERT INTO workflow.review_events (ticker, fiscal_quarter, event_type, field, old_value, new_value, actor)
      VALUES (NEW.ticker, NEW.fiscal_quarter,
              CASE WHEN f = ANY(machine_fields) THEN 'machine_refresh'
                   WHEN f = 'status' THEN 'status_change'
                   WHEN f = 'analyst_notes' THEN 'note' ELSE 'edit' END,
              f, left(to_jsonb(OLD) ->> f, 500), left(to_jsonb(NEW) ->> f, 500), who);
    END IF;
  END LOOP;
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS trg_stamp_first_edit ON workflow.update_reviews;
CREATE TRIGGER trg_stamp_first_edit BEFORE UPDATE ON workflow.update_reviews
  FOR EACH ROW EXECUTE FUNCTION workflow.stamp_first_edit();
DROP TRIGGER IF EXISTS trg_log_review_change ON workflow.update_reviews;
CREATE TRIGGER trg_log_review_change AFTER INSERT OR UPDATE ON workflow.update_reviews
  FOR EACH ROW EXECUTE FUNCTION workflow.log_review_change();

-- Lakehouse Sync (CDC) to Unity Catalog needs full row images (D-044)
ALTER TABLE workflow.update_reviews REPLICA IDENTITY FULL;
ALTER TABLE workflow.review_events REPLICA IDENTITY FULL;

COMMENT ON TABLE workflow.update_reviews IS 'One review per issuer update (ticker x fiscal_quarter). Machine columns refreshed from gold; human columns owned by the app. Synthetic demo.';
COMMENT ON TABLE workflow.review_events IS 'Append-only history: one row per changed field, with actor and time. Synthetic demo.';
