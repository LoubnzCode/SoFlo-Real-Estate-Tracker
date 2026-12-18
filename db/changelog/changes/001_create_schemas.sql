
--liquibase formatted sql

--changeset lou:001-create-schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS marts;
--rollback DROP SCHEMA marts; DROP SCHEMA staging; DROP SCHEMA raw;