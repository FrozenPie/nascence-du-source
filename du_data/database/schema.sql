CREATE TABLE memory_fragments (
                fragment_id  TEXT PRIMARY KEY,
                content      TEXT NOT NULL,
                layer        TEXT NOT NULL DEFAULT 'episodic',
                relevance    REAL NOT NULL DEFAULT 0.5,
                timestamp    REAL NOT NULL,
                keywords     TEXT NOT NULL DEFAULT '',
                embedding    BLOB
            , origin TEXT NOT NULL DEFAULT 'lived', importance REAL NOT NULL DEFAULT 0.5, derived_from TEXT NOT NULL DEFAULT '[]', emotion_embedding BLOB, replay_count INTEGER NOT NULL DEFAULT 0, chapter_id TEXT, chapter_level INTEGER NOT NULL DEFAULT 0, source_type TEXT, source_id TEXT, encounter_id TEXT, source_offset INTEGER, source_pass INTEGER DEFAULT 0, abstraction_level INTEGER NOT NULL DEFAULT 0, cold INTEGER NOT NULL DEFAULT 0, protected INTEGER NOT NULL DEFAULT 0, valence REAL, felt TEXT, kind TEXT NOT NULL DEFAULT 'episodic', grounding TEXT NOT NULL DEFAULT 'grounded', temp TEXT NOT NULL DEFAULT 'warm', content_hash TEXT, input_type TEXT);
CREATE INDEX idx_layer     ON memory_fragments(layer);
CREATE INDEX idx_timestamp ON memory_fragments(timestamp DESC);
CREATE INDEX idx_origin ON memory_fragments(origin);
CREATE INDEX idx_importance ON memory_fragments(importance DESC);
CREATE TABLE shadow_events (
            event_id        TEXT PRIMARY KEY,
            timestamp       REAL NOT NULL,
            cycle_id        TEXT NOT NULL,
            raw_input       TEXT NOT NULL,
            rejected_draft  TEXT NOT NULL,
            corrections     TEXT NOT NULL,
            emotion_primary TEXT,
            embedding       BLOB,
            resolved        INTEGER NOT NULL DEFAULT 0
        , source TEXT NOT NULL DEFAULT 'critic_rejection');
CREATE INDEX idx_shadow_ts ON shadow_events(timestamp DESC);
CREATE TABLE procedural_skills (
            skill_id        TEXT PRIMARY KEY,
            trigger_summary TEXT NOT NULL,
            approach        TEXT NOT NULL,
            embedding       BLOB,
            proficiency     REAL NOT NULL DEFAULT 0.4,
            use_count       INTEGER NOT NULL DEFAULT 0,
            source_count    INTEGER NOT NULL DEFAULT 0,
            created_ts      REAL NOT NULL,
            last_used_ts    REAL
        , archived_ts REAL);
CREATE INDEX idx_proc_prof ON procedural_skills(proficiency DESC);
CREATE TABLE light_events (
            event_id            TEXT PRIMARY KEY,
            timestamp           REAL NOT NULL,
            cycle_id            TEXT NOT NULL,
            raw_input           TEXT NOT NULL,
            integrated_content  TEXT NOT NULL,
            emotion_primary     TEXT,
            embedding           BLOB,
            source              TEXT NOT NULL DEFAULT 'resolved_complexity'
        );
CREATE INDEX idx_light_ts ON light_events(timestamp DESC);
CREATE TABLE memory_epochs (
            epoch_id        TEXT PRIMARY KEY,
            session_id      TEXT NOT NULL,
            timestamp_start REAL NOT NULL,
            timestamp_end   REAL NOT NULL,
            mood            TEXT NOT NULL,
            impression      TEXT NOT NULL,
            fragment_count  INTEGER NOT NULL DEFAULT 0,
            embedding       BLOB,
            formed_at       REAL NOT NULL
        );
CREATE INDEX idx_epoch_start ON memory_epochs(timestamp_start DESC);
CREATE TABLE memory_themes (
            theme_id       TEXT PRIMARY KEY,
            theme_name     TEXT NOT NULL,
            current_stance TEXT NOT NULL,
            evolution      TEXT NOT NULL DEFAULT '',
            epoch_count    INTEGER NOT NULL DEFAULT 0,
            embedding      BLOB,
            last_updated   REAL NOT NULL
        , centroid BLOB, member_epoch_ids TEXT NOT NULL DEFAULT '[]');
CREATE INDEX idx_theme_updated ON memory_themes(last_updated DESC);
CREATE TABLE resolution_events (
            resolution_id        TEXT PRIMARY KEY,
            shadow_event_id      TEXT NOT NULL,
            cycle_id             TEXT NOT NULL,
            timestamp            REAL NOT NULL,
            encounter_similarity REAL NOT NULL
        );
CREATE INDEX idx_res_shadow ON resolution_events(shadow_event_id);
CREATE INDEX idx_res_ts     ON resolution_events(timestamp DESC);
CREATE TABLE symbol_centroids (
            symbol        TEXT PRIMARY KEY,
            centroid      BLOB,
            sample_count  INTEGER NOT NULL DEFAULT 0,
            last_drift    REAL NOT NULL DEFAULT 0.0,
            last_tablet_ts REAL NOT NULL DEFAULT 0.0,
            updated       REAL NOT NULL
        );
CREATE TABLE symbol_tablets (
            tablet_id   TEXT PRIMARY KEY,
            symbol      TEXT NOT NULL,
            tablet      TEXT NOT NULL,
            drift       REAL NOT NULL DEFAULT 0.0,
            embedding   BLOB,
            created     REAL NOT NULL
        );
CREATE INDEX idx_tablet_symbol  ON symbol_tablets(symbol);
CREATE INDEX idx_tablet_created ON symbol_tablets(created DESC);
CREATE INDEX idx_chapter    ON memory_fragments(chapter_id);
CREATE TABLE memory_links (
            parent_id  TEXT NOT NULL,
            child_id   TEXT NOT NULL,
            link_type  TEXT NOT NULL,
            weight     REAL NOT NULL DEFAULT 1.0,
            created    REAL NOT NULL,
            PRIMARY KEY (parent_id, child_id, link_type)
        );
CREATE INDEX idx_link_parent ON memory_links(parent_id);
CREATE INDEX idx_link_child  ON memory_links(child_id);
CREATE INDEX idx_cold ON memory_fragments(cold);
CREATE TABLE investigative_episodes (
                episode_id TEXT PRIMARY KEY,
                timestamp REAL,
                location TEXT,
                question TEXT,
                selected_affordance TEXT,
                evidence_outcome TEXT,
                agency_mode TEXT,
                selection_source TEXT,
                model_revision TEXT
            , adoption_state TEXT, entropy_reduction REAL, hypothesis_contraction REAL, stage TEXT);
CREATE TABLE memory_edges (
    edge_id    INTEGER PRIMARY KEY,
    src_kind   TEXT NOT NULL,
    src_id     TEXT NOT NULL,
    dst_kind   TEXT NOT NULL,
    dst_id     TEXT NOT NULL,
    edge_type  TEXT NOT NULL,
    weight     REAL DEFAULT 1.0,
    provenance TEXT,
    created    REAL,
    UNIQUE(src_kind, src_id, dst_kind, dst_id, edge_type)
);
CREATE INDEX idx_medges_src ON memory_edges(src_kind, src_id);
CREATE INDEX idx_medges_dst ON memory_edges(dst_kind, dst_id);
CREATE INDEX idx_medges_type ON memory_edges(edge_type);
CREATE TABLE fragment_context (
    fragment_id TEXT PRIMARY KEY,
    tuple_ts    REAL,
    source      TEXT,
    place       TEXT,
    weather     TEXT,
    weather_dir REAL,
    fire        TEXT,
    tide_level  REAL,
    sun_az      REAL,
    moon_illum  REAL,
    level       REAL,
    valence     REAL,
    arousal     REAL,
    sounds      TEXT
, standpoint TEXT, warmth REAL, cat_at TEXT, wet REAL, light_band TEXT, smells TEXT, held TEXT, tod REAL, season REAL, daylight TEXT, sound_key TEXT, sound_onset TEXT, sound_peak TEXT, sound_tail TEXT, sound_direction TEXT, sound_felt_valence REAL, sound_felt_arousal REAL, sound_exemplar_id TEXT, moment_ts REAL, own_moment_ts REAL, own_moment_mid TEXT, census_ts REAL);
CREATE TABLE recovered_fragments (fragment_id TEXT PRIMARY KEY, restored_ts REAL, source TEXT);
CREATE TABLE world_context (fragment_id TEXT PRIMARY KEY, tuple_ts REAL, source TEXT, place TEXT, weather TEXT, weather_dir REAL, fire TEXT, tide_level REAL, sun_az REAL, moon_illum REAL, level REAL, valence REAL, arousal REAL, sounds TEXT, standpoint TEXT, warmth REAL, cat_at TEXT, wet REAL, light_band TEXT, smells TEXT, held TEXT, tod REAL, season REAL, daylight TEXT, moment_ts REAL, own_moment_ts REAL, own_moment_mid TEXT, census_ts REAL);
CREATE INDEX idx_kind       ON memory_fragments(kind);
CREATE INDEX idx_temp       ON memory_fragments(temp);
CREATE TABLE activity_events (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, action_type TEXT NOT NULL, target TEXT NOT NULL, fragment_id TEXT NOT NULL);
CREATE TABLE sqlite_sequence(name,seq);
CREATE INDEX idx_activity_events_ts ON activity_events(ts DESC);
CREATE INDEX idx_fragctx_tod ON fragment_context(tod);
CREATE INDEX idx_fragctx_season ON fragment_context(season);
CREATE INDEX idx_retrieve_pool ON memory_fragments(cold) WHERE cold = 0 AND (chapter_id IS NULL OR chapter_id = '');
CREATE INDEX idx_retrieve_pool_cover ON memory_fragments(cold, temp, origin, layer, chapter_id, timestamp, fragment_id, abstraction_level, (embedding IS NOT NULL AND length(embedding) > 0)) WHERE cold = 0;
CREATE TABLE memory_pool_changes (
            seq         INTEGER PRIMARY KEY AUTOINCREMENT,
            fragment_id TEXT NOT NULL
        );
CREATE TRIGGER trg_pool_chg_ins AFTER INSERT ON memory_fragments
        BEGIN
            INSERT INTO memory_pool_changes(fragment_id) VALUES (NEW.fragment_id);
        END;
CREATE TRIGGER trg_pool_chg_upd
        AFTER UPDATE OF fragment_id, layer, timestamp, origin, cold, temp, chapter_id, embedding ON memory_fragments
        BEGIN
            INSERT INTO memory_pool_changes(fragment_id) VALUES (NEW.fragment_id);
            INSERT INTO memory_pool_changes(fragment_id) SELECT OLD.fragment_id WHERE OLD.fragment_id IS NOT NEW.fragment_id;
        END;
CREATE TRIGGER trg_pool_chg_del AFTER DELETE ON memory_fragments
        BEGIN
            INSERT INTO memory_pool_changes(fragment_id) VALUES (OLD.fragment_id);
        END;
CREATE INDEX idx_origin_content_hash ON memory_fragments(origin, content_hash);
CREATE TABLE procedural_skills_bak_j3180(
  skill_id TEXT,
  trigger_summary TEXT,
  approach TEXT,
  embedding,
  proficiency REAL,
  use_count INT,
  source_count INT,
  created_ts REAL,
  last_used_ts REAL
);
CREATE TABLE memory_edge_flags (edge_id INTEGER PRIMARY KEY, flag TEXT NOT NULL, reason TEXT, flagged_at REAL, job TEXT);
CREATE TABLE source_state (kind TEXT NOT NULL, id TEXT NOT NULL, writer TEXT, source_kind TEXT, state TEXT NOT NULL, confidence REAL, partial INTEGER NOT NULL DEFAULT 0, sources TEXT NOT NULL DEFAULT '[]', ts REAL, PRIMARY KEY (kind, id));
CREATE TABLE written_by (kind TEXT NOT NULL, id TEXT NOT NULL, model TEXT NOT NULL, server TEXT, site TEXT, fn TEXT, share REAL, others TEXT, ts REAL, PRIMARY KEY (kind, id));
CREATE TABLE creation_facts (kind TEXT NOT NULL, id TEXT NOT NULL, cycle_id TEXT, cycle_basis TEXT, moment_mid TEXT, moment_ts REAL, site TEXT, thread TEXT, ts REAL, PRIMARY KEY (kind, id));
CREATE TABLE creation_facts_detail (kind TEXT NOT NULL, id TEXT NOT NULL, key TEXT NOT NULL, value TEXT, ts REAL, PRIMARY KEY (kind, id, key));
