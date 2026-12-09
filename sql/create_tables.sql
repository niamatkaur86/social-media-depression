-- create tables
-- one table for each cleaned dataset, plus the variable map
-- the datasets are kept in separate tables because each survey measures things differently

DROP TABLE IF EXISTS yrbs;
DROP TABLE IF EXISTS hints;
DROP TABLE IF EXISTS path_youth;
DROP TABLE IF EXISTS path_adult;
DROP TABLE IF EXISTS variable_map;

-- YRBS 2023, high school students
CREATE TABLE yrbs (
    id SERIAL PRIMARY KEY,
    age_group TEXT,
    age REAL,
    sex TEXT,
    frequent_social INTEGER,
    depressed INTEGER,
    enough_sleep INTEGER,
    active INTEGER,
    cyberbullied INTEGER,
    weight REAL
);

-- HINTS 6 (2022), adults
CREATE TABLE hints (
    id SERIAL PRIMARY KEY,
    age_group TEXT,
    age REAL,
    sex TEXT,
    frequent_social INTEGER,
    depressed INTEGER,
    enough_sleep INTEGER,
    active INTEGER,
    weight REAL
);

-- PATH Wave 6, youth ages 12 to 17
CREATE TABLE path_youth (
    id SERIAL PRIMARY KEY,
    age_group TEXT,
    age REAL,
    sex TEXT,
    frequent_social INTEGER,
    social_code INTEGER,
    depressed INTEGER,
    enough_sleep INTEGER,
    active INTEGER,
    weight REAL
);

-- PATH Wave 6, adults
CREATE TABLE path_adult (
    id SERIAL PRIMARY KEY,
    age_group TEXT,
    age REAL,
    sex TEXT,
    frequent_social INTEGER,
    social_code INTEGER,
    depressed INTEGER,
    enough_sleep INTEGER,
    active INTEGER,
    weight REAL
);

-- variable map: how each survey question became a shared variable
CREATE TABLE variable_map (
    id SERIAL PRIMARY KEY,
    clean_variable TEXT,
    dataset TEXT,
    raw_column TEXT,
    question TEXT,
    raw_values TEXT,
    recoding_rule TEXT,
    status TEXT
);

