-- create tables
-- one table listing the surveys, one table with all cleaned respondents,
-- plus the variable map and the regression results
-- each respondent is linked to its survey, so the surveys stay separate in every query

-- remove existing tables so the script can be rerun
DROP VIEW IF EXISTS depression_by_use;
DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS variable_map;
DROP TABLE IF EXISTS respondents;
DROP TABLE IF EXISTS datasets;
DROP TABLE IF EXISTS yrbs;
DROP TABLE IF EXISTS hints;
DROP TABLE IF EXISTS path_youth;
DROP TABLE IF EXISTS path_adult;

-- datasets: one row per survey
CREATE TABLE datasets (
    dataset_id INTEGER PRIMARY KEY,
    name TEXT UNIQUE,
    full_name TEXT,
    source TEXT,
    survey_year INTEGER,
    age_group TEXT,
    raw_rows INTEGER,
    clean_rows INTEGER
);

-- respondents: one row per person, from all four cleaned files
-- columns a survey does not have are left empty
CREATE TABLE respondents (
    respondent_id SERIAL PRIMARY KEY,
    dataset_id INTEGER REFERENCES datasets(dataset_id),
    age DOUBLE PRECISION,
    sex TEXT,
    frequent_social INTEGER,
    social_code INTEGER,
    depressed INTEGER,
    enough_sleep INTEGER,
    active INTEGER,
    cyberbullied INTEGER,
    weight DOUBLE PRECISION
);

-- variable map: how each survey question became a shared variable
CREATE TABLE variable_map (
    map_id SERIAL PRIMARY KEY,
    dataset_id INTEGER REFERENCES datasets(dataset_id),
    clean_variable TEXT,
    raw_column TEXT,
    question TEXT,
    raw_values TEXT,
    recoding_rule TEXT,
    status TEXT
);

-- results: odds ratios saved by the regression script
CREATE TABLE results (
    result_id SERIAL PRIMARY KEY,
    dataset_id INTEGER REFERENCES datasets(dataset_id),
    model TEXT,
    variable TEXT,
    odds_ratio DOUBLE PRECISION,
    ci_low DOUBLE PRECISION,
    ci_high DOUBLE PRECISION,
    p_value DOUBLE PRECISION,
    n INTEGER
);

-- view: percent depressed by social media use in each survey
CREATE VIEW depression_by_use AS
SELECT d.full_name,
       CASE WHEN r.frequent_social = 1 THEN 'frequent use'
            ELSE 'less frequent use' END AS use_group,
       COUNT(*) AS people,
       ROUND(100.0 * AVG(r.depressed), 1) AS percent_depressed
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
GROUP BY d.full_name, use_group;