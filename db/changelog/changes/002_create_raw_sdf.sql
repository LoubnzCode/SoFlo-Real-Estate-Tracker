--liquibase formatted sql

--changeset lou:002-create-raw-sdf
CREATE TABLE raw.sdf (
    co_no            TEXT,
    parcel_id        TEXT,
    asmnt_yr         TEXT,
    atv_strt         TEXT,
    grp_no           TEXT,
    dor_uc           TEXT,
    nbrhd_cd         TEXT,
    mkt_ar           TEXT,
    census_bk        TEXT,
    sale_id_cd       TEXT,
    sal_chg_cd       TEXT,
    vi_cd            TEXT,
    or_book          TEXT,
    or_page          TEXT,
    clerk_no         TEXT,
    qual_cd          TEXT,
    sale_yr          TEXT,
    sale_mo          TEXT,
    sale_prc         TEXT,
    multi_par_sal    TEXT,
    rs_id            TEXT,
    mp_id            TEXT,
    state_parcel_id  TEXT,
    _source_file     TEXT NOT NULL,
    _loaded_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
--rollback DROP TABLE raw.sdf;

--changeset lou:002-index-raw-sdf
CREATE INDEX ix_raw_sdf_parcel ON raw.sdf (co_no, parcel_id);
CREATE INDEX ix_raw_sdf_source_file ON raw.sdf (_source_file);
--rollback DROP INDEX raw.ix_raw_sdf_source_file; DROP INDEX raw.ix_raw_sdf_parcel;