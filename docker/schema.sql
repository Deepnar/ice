-- ICE v3's database, structure only, at migration step d5e8a1c3b7f2. For a new, empty database (README, Running ICE):
-- the migrations grew with one database and do not run on an empty one.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE public.batch_notes (
    summary_id uuid NOT NULL,
    ordinal integer NOT NULL,
    text text NOT NULL,
    mode text NOT NULL,
    recorded_range text,
    source_ids jsonb NOT NULL,
    batch_ids jsonb NOT NULL,
    embedding public.vector(1024) NOT NULL
);

CREATE TABLE public.batch_summaries (
    id uuid NOT NULL,
    conversation_id uuid NOT NULL,
    start_turn_index integer NOT NULL,
    end_turn_index integer NOT NULL,
    summary_text text NOT NULL,
    embedding public.vector(1024),
    created_at timestamp with time zone,
    source_manifest jsonb
);

CREATE TABLE public.codex_edges (
    id uuid NOT NULL,
    source_id uuid NOT NULL,
    target_id uuid NOT NULL,
    relation text NOT NULL,
    strength double precision,
    source_batch uuid NOT NULL,
    confidence text,
    valid_from timestamp with time zone,
    valid_until timestamp with time zone,
    extraction_confidence double precision DEFAULT '1'::double precision NOT NULL,
    negated boolean DEFAULT false NOT NULL,
    source text DEFAULT 'conversation'::text NOT NULL,
    learned_at timestamp with time zone,
    unlearned_at timestamp with time zone,
    usage_count integer DEFAULT 0 NOT NULL,
    last_accessed_at timestamp with time zone,
    observed_batches uuid[]
);

CREATE TABLE public.codex_entities (
    id uuid NOT NULL,
    canonical_name text NOT NULL,
    aliases text[],
    tags text[],
    properties jsonb,
    context_payload text,
    last_updated timestamp with time zone,
    embedding public.vector(1024),
    entity_type text DEFAULT 'entity'::text NOT NULL,
    description text DEFAULT ''::text NOT NULL,
    project_id uuid,
    source text DEFAULT 'conversation'::text NOT NULL
);

CREATE TABLE public.codex_events (
    id uuid NOT NULL,
    entity_id uuid NOT NULL,
    event_type text NOT NULL,
    payload jsonb,
    "timestamp" timestamp with time zone,
    batch_source uuid NOT NULL,
    compacted boolean
);

CREATE TABLE public.codex_fact_entities (
    fact_id uuid NOT NULL,
    entity_id uuid NOT NULL,
    role text NOT NULL
);

CREATE TABLE public.codex_fact_sources (
    fact_id uuid NOT NULL,
    source_batch uuid NOT NULL,
    window_sha256 text NOT NULL,
    episodic_id uuid,
    conversation_id uuid,
    "window" jsonb NOT NULL,
    quote text NOT NULL,
    recorded_at timestamp with time zone,
    verification jsonb NOT NULL,
    created_at timestamp with time zone
);

CREATE TABLE public.codex_facts (
    id uuid NOT NULL,
    text text NOT NULL,
    text_sha256 text NOT NULL,
    speaker text NOT NULL,
    modality text NOT NULL,
    subject text DEFAULT ''::text NOT NULL,
    relation text DEFAULT ''::text NOT NULL,
    object text DEFAULT ''::text NOT NULL,
    negated boolean DEFAULT false NOT NULL,
    embedding public.vector(1024),
    confidence double precision,
    support_count integer DEFAULT 1 NOT NULL,
    usage double precision DEFAULT '0'::double precision NOT NULL,
    last_used_at timestamp with time zone,
    mentioned_at timestamp with time zone NOT NULL,
    valid_from timestamp with time zone NOT NULL,
    valid_until timestamp with time zone,
    superseded_by uuid,
    flags jsonb DEFAULT '[]'::jsonb NOT NULL,
    created_at timestamp with time zone
);

CREATE TABLE public.cold_chunks (
    id uuid NOT NULL,
    turn_id uuid NOT NULL,
    chunk_index integer NOT NULL,
    chunk_text text NOT NULL,
    embedding public.vector(1024)
);

CREATE TABLE public.cold_storage (
    id uuid NOT NULL,
    archived_at timestamp with time zone,
    raw_text text NOT NULL,
    summary_text text,
    topic_tags text[],
    "timestamp" timestamp with time zone NOT NULL,
    conversation_id uuid,
    is_private boolean DEFAULT false NOT NULL,
    batch_id uuid,
    embedding public.vector(1024),
    source_spans jsonb,
    ts_provenance text,
    summary_coverage double precision,
    representation_verification jsonb,
    abstract_text text,
    lossless_flag boolean,
    inject_raw boolean,
    session_id uuid,
    intent_tags text[],
    context_reliance text,
    idempotency_key text,
    cluster_ids uuid[],
    cluster_id uuid,
    batch_summary_id uuid,
    is_document boolean,
    decay_score double precision
);

CREATE TABLE public.context_clusters (
    id uuid NOT NULL,
    name text NOT NULL,
    description text,
    created_at timestamp with time zone,
    updated_at timestamp with time zone,
    embedding public.vector(1024),
    tags text[],
    conversation_id uuid
);

CREATE TABLE public.conversation_notes (
    conversation_id uuid NOT NULL,
    ordinal integer NOT NULL,
    text text NOT NULL,
    mode text NOT NULL,
    recorded_range text,
    source_ids jsonb NOT NULL,
    batch_ids jsonb NOT NULL,
    embedding public.vector(1024) NOT NULL
);

CREATE TABLE public.conversation_summaries (
    conversation_id uuid NOT NULL,
    summary_text text NOT NULL,
    covers_through timestamp with time zone,
    covers_turns integer DEFAULT 0 NOT NULL,
    embedding public.vector(1024),
    updated_at timestamp with time zone,
    source_manifest jsonb
);

CREATE TABLE public.conversations (
    id uuid NOT NULL,
    created_at timestamp with time zone,
    memory_scope_type text NOT NULL,
    cluster_ids uuid[],
    sticky_model text,
    consecutive_shifts integer DEFAULT 0 NOT NULL,
    project_id uuid,
    included_conversation_ids uuid[],
    excluded_conversation_ids uuid[],
    excluded_cluster_ids uuid[],
    kind text DEFAULT 'chat'::text NOT NULL
);

CREATE TABLE public.curated_labels (
    id uuid NOT NULL,
    batch_id uuid NOT NULL,
    prompt text NOT NULL,
    corrected_topic_labels text[],
    corrected_intent_labels text[],
    corrected_context_reliance text NOT NULL,
    created_at timestamp with time zone,
    corrected_context_labels text[] DEFAULT '{}'::text[],
    schema_version integer DEFAULT 1 NOT NULL
);

CREATE TABLE public.projects (
    id uuid NOT NULL,
    name text NOT NULL,
    slug text NOT NULL,
    roots text[] NOT NULL,
    settings jsonb,
    created_at timestamp with time zone
);

CREATE TABLE public.tasks (
    id uuid NOT NULL,
    project_id uuid NOT NULL,
    title text NOT NULL,
    status text DEFAULT 'pending'::text NOT NULL,
    commit_hashes text[],
    files_changed text[],
    created_at timestamp with time zone,
    updated_at timestamp with time zone
);

CREATE VIEW public.daily_checklist AS
 SELECT t.id,
    t.project_id,
    p.slug AS project_slug,
    t.title,
    t.status,
    t.updated_at,
    ((now() - t.updated_at) > '14 days'::interval) AS stale
   FROM (public.tasks t
     JOIN public.projects p ON ((p.id = t.project_id)))
  WHERE (t.status = ANY (ARRAY['pending'::text, 'active'::text]))
  ORDER BY t.updated_at;

CREATE TABLE public.decisions (
    id uuid NOT NULL,
    project_id uuid NOT NULL,
    decision text NOT NULL,
    rationale text,
    alternatives_rejected jsonb,
    files_affected text[],
    decision_type text DEFAULT 'decision'::text NOT NULL,
    source_batch uuid,
    embedding public.vector(1024),
    valid_from timestamp with time zone,
    valid_until timestamp with time zone,
    superseded_by uuid,
    created_at timestamp with time zone
);

CREATE TABLE public.document_links (
    document_id uuid NOT NULL,
    conversation_id uuid NOT NULL,
    enabled boolean DEFAULT true NOT NULL,
    first_enabled_at timestamp with time zone,
    updated_at timestamp with time zone
);

CREATE TABLE public.documents (
    id uuid NOT NULL,
    conversation_id uuid NOT NULL,
    filename text NOT NULL,
    file_type text NOT NULL,
    kind text DEFAULT 'document'::text NOT NULL,
    origin text DEFAULT 'upload'::text NOT NULL,
    sha256 text NOT NULL,
    byte_size bigint DEFAULT '0'::bigint NOT NULL,
    n_sections integer DEFAULT 0 NOT NULL,
    page_count integer,
    source_path text,
    project_id uuid,
    knowledge_shared boolean DEFAULT false NOT NULL,
    shared_at timestamp with time zone,
    status text DEFAULT 'pending'::text NOT NULL,
    error text,
    created_at timestamp with time zone,
    updated_at timestamp with time zone,
    source_text text
);

CREATE TABLE public.episodic_chunks (
    id uuid NOT NULL,
    turn_id uuid NOT NULL,
    chunk_index integer NOT NULL,
    chunk_text text NOT NULL,
    embedding public.vector(1024)
);

CREATE TABLE public.episodic_cluster_links (
    episodic_id uuid NOT NULL,
    cluster_id uuid NOT NULL
);

CREATE TABLE public.episodic_memory (
    id uuid NOT NULL,
    conversation_id uuid NOT NULL,
    cluster_id uuid,
    parent_message_id uuid,
    batch_id uuid NOT NULL,
    "timestamp" timestamp with time zone,
    topic_tags text[],
    intent_tags text[],
    context_reliance text NOT NULL,
    entropy_score double precision,
    lossless_flag boolean,
    raw_text text NOT NULL,
    summary_text text,
    embedding public.vector(1024),
    decay_score double precision,
    access_count integer,
    is_archived boolean,
    is_bookmarked boolean,
    decay_immune boolean,
    idempotency_key text NOT NULL,
    inject_raw boolean DEFAULT true,
    is_document boolean,
    session_id uuid,
    is_private boolean DEFAULT false NOT NULL,
    summary_coverage double precision,
    abstract_text text,
    ts_provenance text DEFAULT 'original'::text NOT NULL,
    decay_immune_until timestamp with time zone,
    promoted_document_id uuid,
    batch_summary_id uuid,
    source_spans jsonb,
    representation_verification jsonb
);

CREATE TABLE public.idempotency_keys (
    key text NOT NULL,
    processed_at timestamp with time zone
);

CREATE TABLE public.import_conversations (
    content_hash text NOT NULL,
    import_id uuid,
    conversation_id uuid NOT NULL,
    title text,
    n_turns integer DEFAULT 0 NOT NULL,
    imported_at timestamp with time zone
);

CREATE TABLE public.import_runs (
    id uuid NOT NULL,
    source_path text NOT NULL,
    source_format text NOT NULL,
    policy text NOT NULL,
    kind text DEFAULT 'replay'::text NOT NULL,
    status text DEFAULT 'running'::text NOT NULL,
    total_conversations integer DEFAULT 0 NOT NULL,
    total_turns integer DEFAULT 0 NOT NULL,
    done_conversations integer DEFAULT 0 NOT NULL,
    done_turns integer DEFAULT 0 NOT NULL,
    skipped_conversations integer DEFAULT 0 NOT NULL,
    failed_turns integer DEFAULT 0 NOT NULL,
    started_at timestamp with time zone,
    updated_at timestamp with time zone,
    finished_at timestamp with time zone,
    error text,
    report jsonb
);

CREATE TABLE public.maintenance_ledger (
    job_name text NOT NULL,
    last_started timestamp with time zone,
    last_finished timestamp with time zone,
    last_status text,
    last_error text,
    runs integer DEFAULT 0 NOT NULL
);

CREATE TABLE public.memory_slots (
    id uuid NOT NULL,
    slot_name text NOT NULL,
    content text,
    token_count integer,
    version integer,
    last_updated timestamp with time zone,
    updated_by text NOT NULL,
    is_active boolean,
    scope_tier text DEFAULT 'global'::text NOT NULL,
    project_id uuid,
    conversation_id uuid
);

CREATE TABLE public.procedural_memory (
    id uuid NOT NULL,
    pattern_name text NOT NULL,
    pattern_description text,
    topic_tags text[],
    trigger_conditions jsonb,
    reinforcement_count integer,
    confidence_score double precision,
    first_observed timestamp with time zone,
    last_observed timestamp with time zone,
    is_active boolean,
    source_batch_ids uuid[],
    embedding public.vector(1024),
    project_id uuid
);

CREATE TABLE public.project_state (
    project_id uuid NOT NULL,
    goal text,
    current_branch text,
    last_task_id uuid,
    last_session_at timestamp with time zone,
    last_reconciled_commit text,
    updated_at timestamp with time zone
);

CREATE TABLE public.review_queue (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    item_type text NOT NULL,
    item_content jsonb DEFAULT '{}'::jsonb,
    status text DEFAULT 'pending'::text,
    created_at timestamp with time zone DEFAULT now()
);

CREATE TABLE public.session_replays (
    id uuid NOT NULL,
    conversation_id uuid NOT NULL,
    event_sequence jsonb[],
    created_at timestamp with time zone
);

CREATE TABLE public.session_summaries (
    id uuid NOT NULL,
    conversation_id uuid,
    session_date date,
    topics_covered text[],
    decisions_made text,
    unresolved_items text,
    entities_updated text[] DEFAULT '{}'::text[],
    patterns_observed text[] DEFAULT '{}'::text[]
);

CREATE TABLE public.store_meta (
    key text NOT NULL,
    value jsonb,
    updated_at timestamp with time zone
);

ALTER TABLE ONLY public.batch_notes
    ADD CONSTRAINT batch_notes_pkey PRIMARY KEY (summary_id, ordinal);

ALTER TABLE ONLY public.batch_summaries
    ADD CONSTRAINT batch_summaries_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.codex_edges
    ADD CONSTRAINT codex_edges_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.codex_entities
    ADD CONSTRAINT codex_entities_canonical_name_key UNIQUE (canonical_name);

ALTER TABLE ONLY public.codex_entities
    ADD CONSTRAINT codex_entities_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.codex_events
    ADD CONSTRAINT codex_events_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.codex_fact_entities
    ADD CONSTRAINT codex_fact_entities_pkey PRIMARY KEY (fact_id, entity_id, role);

ALTER TABLE ONLY public.codex_fact_sources
    ADD CONSTRAINT codex_fact_sources_pkey PRIMARY KEY (fact_id, source_batch, window_sha256);

ALTER TABLE ONLY public.codex_facts
    ADD CONSTRAINT codex_facts_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.cold_chunks
    ADD CONSTRAINT cold_chunks_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.cold_storage
    ADD CONSTRAINT cold_storage_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.context_clusters
    ADD CONSTRAINT context_clusters_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.conversation_notes
    ADD CONSTRAINT conversation_notes_pkey PRIMARY KEY (conversation_id, ordinal);

ALTER TABLE ONLY public.conversation_summaries
    ADD CONSTRAINT conversation_summaries_pkey PRIMARY KEY (conversation_id);

ALTER TABLE ONLY public.conversations
    ADD CONSTRAINT conversations_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.curated_labels
    ADD CONSTRAINT curated_labels_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.decisions
    ADD CONSTRAINT decisions_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.document_links
    ADD CONSTRAINT document_links_pkey PRIMARY KEY (document_id, conversation_id);

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_sha256_key UNIQUE (sha256);

ALTER TABLE ONLY public.episodic_chunks
    ADD CONSTRAINT episodic_chunks_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.episodic_cluster_links
    ADD CONSTRAINT episodic_cluster_links_pkey PRIMARY KEY (episodic_id, cluster_id);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT episodic_memory_idempotency_key_key UNIQUE (idempotency_key);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT episodic_memory_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.idempotency_keys
    ADD CONSTRAINT idempotency_keys_pkey PRIMARY KEY (key);

ALTER TABLE ONLY public.import_conversations
    ADD CONSTRAINT import_conversations_pkey PRIMARY KEY (content_hash);

ALTER TABLE ONLY public.import_runs
    ADD CONSTRAINT import_runs_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.maintenance_ledger
    ADD CONSTRAINT maintenance_ledger_pkey PRIMARY KEY (job_name);

ALTER TABLE ONLY public.memory_slots
    ADD CONSTRAINT memory_slots_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.procedural_memory
    ADD CONSTRAINT procedural_memory_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.project_state
    ADD CONSTRAINT project_state_pkey PRIMARY KEY (project_id);

ALTER TABLE ONLY public.projects
    ADD CONSTRAINT projects_name_key UNIQUE (name);

ALTER TABLE ONLY public.projects
    ADD CONSTRAINT projects_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.projects
    ADD CONSTRAINT projects_slug_key UNIQUE (slug);

ALTER TABLE ONLY public.review_queue
    ADD CONSTRAINT review_queue_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.session_replays
    ADD CONSTRAINT session_replays_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.session_summaries
    ADD CONSTRAINT session_summaries_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.store_meta
    ADD CONSTRAINT store_meta_pkey PRIMARY KEY (key);

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_pkey PRIMARY KEY (id);

CREATE INDEX idx_batch_notes_embedding ON public.batch_notes USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_batch_summaries_embedding ON public.batch_summaries USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_codex_entities_embedding ON public.codex_entities USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_context_clusters_embedding ON public.context_clusters USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_conversation_notes_embedding ON public.conversation_notes USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_conversation_summaries_embedding ON public.conversation_summaries USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_decisions_embedding ON public.decisions USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_episodic_chunks_embedding ON public.episodic_chunks USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_episodic_memory_embedding ON public.episodic_memory USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX idx_episodic_memory_unsummarised ON public.episodic_memory USING btree ("timestamp") WHERE (batch_summary_id IS NULL);

CREATE INDEX idx_procedural_memory_embedding ON public.procedural_memory USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX ix_codex_edges_learned ON public.codex_edges USING btree (learned_at, unlearned_at);

CREATE INDEX ix_codex_edges_source_valid ON public.codex_edges USING btree (source_id, valid_until);

CREATE INDEX ix_codex_edges_target_valid ON public.codex_edges USING btree (target_id, valid_until);

CREATE INDEX ix_codex_entities_merge_key ON public.codex_entities USING btree (((properties ->> 'merge_key'::text))) WHERE ((properties ->> 'merged_into'::text) IS NULL);

CREATE INDEX ix_codex_entities_project_source ON public.codex_entities USING btree (project_id, source);

CREATE INDEX ix_codex_fact_entities_entity_id ON public.codex_fact_entities USING btree (entity_id);

CREATE INDEX ix_codex_fact_sources_conversation_id ON public.codex_fact_sources USING btree (conversation_id);

CREATE INDEX ix_codex_fact_sources_episodic_id ON public.codex_fact_sources USING btree (episodic_id);

CREATE INDEX ix_codex_fact_sources_source_batch ON public.codex_fact_sources USING btree (source_batch);

CREATE INDEX ix_codex_facts_current ON public.codex_facts USING btree (mentioned_at) WHERE (valid_until IS NULL);

CREATE INDEX ix_codex_facts_embedding ON public.codex_facts USING hnsw (embedding public.vector_cosine_ops);

CREATE INDEX ix_codex_facts_lexical ON public.codex_facts USING gin (to_tsvector('english'::regconfig, text));

CREATE INDEX ix_codex_facts_text_sha256 ON public.codex_facts USING btree (text_sha256);

CREATE INDEX ix_cold_chunks_turn_id ON public.cold_chunks USING btree (turn_id);

CREATE INDEX ix_cold_storage_batch_summary_id ON public.cold_storage USING btree (batch_summary_id);

CREATE INDEX ix_cold_storage_timestamp ON public.cold_storage USING btree ("timestamp");

CREATE INDEX ix_conversations_kind ON public.conversations USING btree (kind) WHERE (kind <> 'chat'::text);

CREATE INDEX ix_decisions_project_valid ON public.decisions USING btree (project_id, valid_until);

CREATE INDEX ix_document_links_conversation ON public.document_links USING btree (conversation_id) WHERE enabled;

CREATE INDEX ix_documents_conversation_id ON public.documents USING btree (conversation_id);

CREATE INDEX ix_episodic_chunks_turn_id ON public.episodic_chunks USING btree (turn_id);

CREATE INDEX ix_episodic_memory_batch_id ON public.episodic_memory USING btree (batch_id);

CREATE INDEX ix_episodic_memory_conversation_id ON public.episodic_memory USING btree (conversation_id);

CREATE INDEX ix_episodic_memory_decay_score ON public.episodic_memory USING btree (decay_score);

CREATE INDEX ix_episodic_memory_is_private ON public.episodic_memory USING btree (is_private);

CREATE INDEX ix_episodic_memory_lossless_flag ON public.episodic_memory USING btree (lossless_flag);

CREATE INDEX ix_episodic_memory_session_id ON public.episodic_memory USING btree (session_id);

CREATE INDEX ix_episodic_memory_timestamp ON public.episodic_memory USING btree ("timestamp");

CREATE INDEX ix_import_conversations_import_id ON public.import_conversations USING btree (import_id);

CREATE INDEX ix_tasks_project_status ON public.tasks USING btree (project_id, status);

CREATE UNIQUE INDEX uq_memory_slots_name_tier_anchor ON public.memory_slots USING btree (slot_name, scope_tier, project_id, conversation_id) NULLS NOT DISTINCT;

ALTER TABLE ONLY public.batch_notes
    ADD CONSTRAINT batch_notes_summary_id_fkey FOREIGN KEY (summary_id) REFERENCES public.batch_summaries(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.batch_summaries
    ADD CONSTRAINT batch_summaries_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.codex_edges
    ADD CONSTRAINT codex_edges_source_id_fkey FOREIGN KEY (source_id) REFERENCES public.codex_entities(id);

ALTER TABLE ONLY public.codex_edges
    ADD CONSTRAINT codex_edges_target_id_fkey FOREIGN KEY (target_id) REFERENCES public.codex_entities(id);

ALTER TABLE ONLY public.codex_events
    ADD CONSTRAINT codex_events_entity_id_fkey FOREIGN KEY (entity_id) REFERENCES public.codex_entities(id);

ALTER TABLE ONLY public.codex_fact_entities
    ADD CONSTRAINT codex_fact_entities_entity_id_fkey FOREIGN KEY (entity_id) REFERENCES public.codex_entities(id);

ALTER TABLE ONLY public.codex_fact_entities
    ADD CONSTRAINT codex_fact_entities_fact_id_fkey FOREIGN KEY (fact_id) REFERENCES public.codex_facts(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.codex_fact_sources
    ADD CONSTRAINT codex_fact_sources_fact_id_fkey FOREIGN KEY (fact_id) REFERENCES public.codex_facts(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.codex_facts
    ADD CONSTRAINT codex_facts_superseded_by_fkey FOREIGN KEY (superseded_by) REFERENCES public.codex_facts(id);

ALTER TABLE ONLY public.cold_chunks
    ADD CONSTRAINT cold_chunks_turn_id_fkey FOREIGN KEY (turn_id) REFERENCES public.cold_storage(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.cold_storage
    ADD CONSTRAINT cold_storage_batch_summary_id_fkey FOREIGN KEY (batch_summary_id) REFERENCES public.batch_summaries(id) ON DELETE SET NULL;

ALTER TABLE ONLY public.context_clusters
    ADD CONSTRAINT context_clusters_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.conversation_notes
    ADD CONSTRAINT conversation_notes_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversation_summaries(conversation_id) ON DELETE CASCADE;

ALTER TABLE ONLY public.conversation_summaries
    ADD CONSTRAINT conversation_summaries_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.decisions
    ADD CONSTRAINT decisions_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);

ALTER TABLE ONLY public.document_links
    ADD CONSTRAINT document_links_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.document_links
    ADD CONSTRAINT document_links_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.documents(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);

ALTER TABLE ONLY public.episodic_chunks
    ADD CONSTRAINT episodic_chunks_turn_id_fkey FOREIGN KEY (turn_id) REFERENCES public.episodic_memory(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.episodic_cluster_links
    ADD CONSTRAINT episodic_cluster_links_cluster_id_fkey FOREIGN KEY (cluster_id) REFERENCES public.context_clusters(id);

ALTER TABLE ONLY public.episodic_cluster_links
    ADD CONSTRAINT episodic_cluster_links_episodic_id_fkey FOREIGN KEY (episodic_id) REFERENCES public.episodic_memory(id);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT episodic_memory_cluster_id_fkey FOREIGN KEY (cluster_id) REFERENCES public.context_clusters(id);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT episodic_memory_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT episodic_memory_parent_message_id_fkey FOREIGN KEY (parent_message_id) REFERENCES public.episodic_memory(id);

ALTER TABLE ONLY public.conversations
    ADD CONSTRAINT fk_conversations_project FOREIGN KEY (project_id) REFERENCES public.projects(id);

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT fk_episodic_memory_batch_summary_id FOREIGN KEY (batch_summary_id) REFERENCES public.batch_summaries(id) ON DELETE SET NULL;

ALTER TABLE ONLY public.episodic_memory
    ADD CONSTRAINT fk_episodic_promoted_document FOREIGN KEY (promoted_document_id) REFERENCES public.documents(id);

ALTER TABLE ONLY public.memory_slots
    ADD CONSTRAINT fk_memory_slots_conversation FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.memory_slots
    ADD CONSTRAINT fk_memory_slots_project FOREIGN KEY (project_id) REFERENCES public.projects(id);

ALTER TABLE ONLY public.import_conversations
    ADD CONSTRAINT import_conversations_import_id_fkey FOREIGN KEY (import_id) REFERENCES public.import_runs(id);

ALTER TABLE ONLY public.project_state
    ADD CONSTRAINT project_state_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);

ALTER TABLE ONLY public.session_replays
    ADD CONSTRAINT session_replays_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.session_summaries
    ADD CONSTRAINT session_summaries_conversation_id_fkey FOREIGN KEY (conversation_id) REFERENCES public.conversations(id);

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);
