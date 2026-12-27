-- Run once. Creates the raw tables that Python loads into.
create schema if not exists raw;
create schema if not exists ai;

create table if not exists raw.prices (
    trade_date  date        not null,
    ticker      text        not null,
    open        numeric,
    high        numeric,
    low         numeric,
    close       numeric     not null,
    adj_close   numeric     not null,
    volume      bigint,
    loaded_at   timestamptz not null default now()
);

create table if not exists raw.matches (
    season      text        not null,
    match_date  date        not null,
    kickoff     text,
    home_team   text        not null,
    away_team   text        not null,
    home_goals  int         not null,
    away_goals  int         not null,
    full_time_result text   not null,
    odds_home   numeric,
    odds_draw   numeric,
    odds_away   numeric,
    loaded_at   timestamptz not null default now()
);

create table if not exists raw.headlines (
    article_id      text        not null,
    published_at    timestamptz not null,
    headline        text        not null,
    trail_text      text,
    is_match_report boolean     not null,
    url             text,
    loaded_at       timestamptz not null default now()
);

create table if not exists raw.rejects (
    source      text        not null,
    reason      text        not null,
    row_data    text        not null,
    loaded_at   timestamptz not null default now()
);

create table if not exists ai.llm_outputs (
    article_id     text        not null,
    task           text        not null,
    model          text        not null,
    prompt_version text        not null,
    prompt         text        not null,
    raw_output     text        not null,
    label          text,
    score          int,
    created_at     timestamptz not null default now(),
    primary key (article_id, task, model, prompt_version)
);