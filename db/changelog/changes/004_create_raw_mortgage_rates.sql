
--liquibase formatted sql

--changeset lou:004-create-raw-mortgage-rates
CREATE TABLE raw.mortgage_rates (
    obs_date     DATE PRIMARY KEY,
    rate_30yr    NUMERIC(5,2),
    _loaded_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
--rollback DROP TABLE raw.mortgage_rates;