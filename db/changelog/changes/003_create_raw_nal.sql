
--liquibase formatted sql

--changeset lou:003-create-raw-nal
CREATE TABLE raw.nal (
    -- keys
    co_no            TEXT,
    parcel_id        TEXT,
    file_t           TEXT,
    asmnt_yr         TEXT,
    state_par_id     TEXT,
    alt_key          TEXT,

    -- land use
    dor_uc           TEXT,
    pa_uc            TEXT,

    -- values
    jv               TEXT,
    jv_chng          TEXT,
    av_sd            TEXT,
    tv_sd            TEXT,
    lnd_val          TEXT,
    jv_hmstd         TEXT,
    spec_feat_val    TEXT,

    -- land and building
    lnd_sqfoot       TEXT,
    lnd_unts_cd      TEXT,
    no_lnd_unts      TEXT,
    imp_qual         TEXT,
    const_class      TEXT,
    eff_yr_blt       TEXT,
    act_yr_blt       TEXT,
    tot_lvg_area     TEXT,
    no_buldng        TEXT,
    no_res_unts      TEXT,

    -- location
    phy_addr1        TEXT,
    phy_addr2        TEXT,
    phy_city         TEXT,
    phy_zipcd        TEXT,
    mkt_ar           TEXT,
    nbrhd_cd         TEXT,
    census_bk        TEXT,
    twn              TEXT,
    rng              TEXT,
    sec              TEXT,

    -- owner location only (no names), for out-of-state investor analysis
    own_state        TEXT,

    -- homestead exemption (owner-occupied flag)
    exmpt_01         TEXT,

    -- two most recent sales
    sale_prc1        TEXT,
    sale_yr1         TEXT,
    sale_mo1         TEXT,
    qual_cd1         TEXT,
    multi_par_sal1   TEXT,
    sale_prc2        TEXT,
    sale_yr2         TEXT,
    sale_mo2         TEXT,
    qual_cd2         TEXT,
    multi_par_sal2   TEXT,

    -- load metadata
    _source_file     TEXT NOT NULL,
    _loaded_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
--rollback DROP TABLE raw.nal;

--changeset lou:003-index-raw-nal
CREATE INDEX ix_raw_nal_parcel ON raw.nal (co_no, parcel_id);
CREATE INDEX ix_raw_nal_zip ON raw.nal (phy_zipcd);
CREATE INDEX ix_raw_nal_source_file ON raw.nal (_source_file);
--rollback DROP INDEX raw.ix_raw_nal_source_file; DROP INDEX raw.ix_raw_nal_zip; DROP INDEX raw.ix_raw_nal_parcel;