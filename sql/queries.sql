-- queries

-- 1. how many people are in each dataset
--    people should match clean_rows
SELECT d.name AS dataset, d.raw_rows, d.clean_rows, COUNT(*) AS people
FROM datasets d
JOIN respondents r ON r.dataset_id = d.dataset_id
GROUP BY d.name, d.raw_rows, d.clean_rows
ORDER BY d.name;

-- 2. percent depressed among less frequent and frequent social media users (YRBS)
SELECT r.frequent_social,
       COUNT(*) AS people,
       ROUND(AVG(r.depressed) * 100, 1) AS percent_depressed
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
WHERE d.name = 'yrbs'
GROUP BY r.frequent_social
ORDER BY r.frequent_social;

-- 3. the same comparison in every dataset, side by side
--    uses the view from create_tables.sql
SELECT * FROM depression_by_use
ORDER BY full_name, use_group;

-- 4. percent depressed by hours of social media use, PATH youth and adults
--    (code 1 = none up to 9 = 7 hours or more, -1 = does not use social media)
SELECT d.age_group, r.social_code,
       COUNT(*) AS people,
       ROUND(AVG(r.depressed) * 100, 1) AS percent_depressed
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
WHERE d.name IN ('path_youth', 'path_adult')
GROUP BY d.age_group, r.social_code
ORDER BY d.age_group, r.social_code;

-- 5. percent depressed by sex and social media use (YRBS)
SELECT r.sex, r.frequent_social,
       COUNT(*) AS people,
       ROUND(AVG(r.depressed) * 100, 1) AS percent_depressed
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
WHERE d.name = 'yrbs' AND r.sex IS NOT NULL
GROUP BY r.sex, r.frequent_social
ORDER BY r.sex, r.frequent_social;

-- 6. how depression is defined in each dataset, from the variable map
SELECT d.name AS dataset, v.raw_column, v.question, v.recoding_rule
FROM variable_map v
JOIN datasets d ON v.dataset_id = d.dataset_id
WHERE v.clean_variable = 'depressed'
ORDER BY d.name;

-- 7. variables that are not available in every dataset
SELECT clean_variable, COUNT(*) AS datasets_with_it
FROM variable_map
WHERE status <> 'not available'
GROUP BY clean_variable
HAVING COUNT(*) < 4
ORDER BY datasets_with_it, clean_variable;

-- 8. gap in percent depressed between frequent and less frequent users
--    biggest gap first
SELECT d.name AS dataset,
       ROUND(AVG(CASE WHEN r.frequent_social = 1 THEN r.depressed END) * 100, 1) AS frequent,
       ROUND(AVG(CASE WHEN r.frequent_social = 0 THEN r.depressed END) * 100, 1) AS less_frequent,
       ROUND(AVG(CASE WHEN r.frequent_social = 1 THEN r.depressed END) * 100
             - AVG(CASE WHEN r.frequent_social = 0 THEN r.depressed END) * 100, 1) AS gap
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
GROUP BY d.name
ORDER BY gap DESC;

-- 9. dataset and sex groups with depression above the overall rate
--    the subquery finds the overall rate across everyone
SELECT d.name AS dataset, r.sex,
       ROUND(AVG(r.depressed) * 100, 1) AS percent_depressed
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
WHERE r.sex IS NOT NULL
GROUP BY d.name, r.sex
HAVING AVG(r.depressed) > (SELECT AVG(depressed) FROM respondents)
ORDER BY percent_depressed DESC;

-- 10. how many people are missing each control variable, by dataset
--     COUNT(column) skips empty values, so the difference is the number missing
SELECT d.name AS dataset,
       COUNT(*) - COUNT(r.sex) AS missing_sex,
       COUNT(*) - COUNT(r.age) AS missing_age,
       COUNT(*) - COUNT(r.enough_sleep) AS missing_sleep,
       COUNT(*) - COUNT(r.active) AS missing_active
FROM respondents r
JOIN datasets d ON r.dataset_id = d.dataset_id
GROUP BY d.name
ORDER BY d.name;

-- 11. odds ratio for social media use from the final model, strongest first
--     run after run_analysis.py, which fills the results table
SELECT d.name AS dataset, d.age_group,
       ROUND(res.odds_ratio::numeric, 2) AS odds_ratio,
       ROUND(res.ci_low::numeric, 2) AS ci_low,
       ROUND(res.ci_high::numeric, 2) AS ci_high,
       res.n
FROM results res
JOIN datasets d ON res.dataset_id = d.dataset_id
WHERE res.variable = 'frequent_social' AND res.model LIKE '3%'
ORDER BY res.odds_ratio DESC;