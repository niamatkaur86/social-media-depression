-- queries

-- 1. how many people are in each dataset
SELECT 'yrbs' AS dataset, COUNT(*) AS people FROM yrbs
UNION ALL
SELECT 'hints', COUNT(*) FROM hints
UNION ALL
SELECT 'path_youth', COUNT(*) FROM path_youth
UNION ALL
SELECT 'path_adult', COUNT(*) FROM path_adult;

-- 2. percent depressed among less frequent and frequent social media users (YRBS)
SELECT frequent_social,
       COUNT(*) AS people,
       ROUND(AVG(depressed) * 100, 1) AS percent_depressed
FROM yrbs
GROUP BY frequent_social
ORDER BY frequent_social;

-- 3. the same comparison in every dataset, side by side
SELECT 'yrbs' AS dataset, frequent_social,
       ROUND(AVG(depressed) * 100, 1) AS percent_depressed
FROM yrbs GROUP BY frequent_social
UNION ALL
SELECT 'hints', frequent_social, ROUND(AVG(depressed) * 100, 1)
FROM hints GROUP BY frequent_social
UNION ALL
SELECT 'path_youth', frequent_social, ROUND(AVG(depressed) * 100, 1)
FROM path_youth GROUP BY frequent_social
UNION ALL
SELECT 'path_adult', frequent_social, ROUND(AVG(depressed) * 100, 1)
FROM path_adult GROUP BY frequent_social
ORDER BY dataset, frequent_social;

-- 4. percent depressed by hours of social media use, PATH youth and adults
--    (code 1 = none up to 9 = 7 hours or more, -1 = does not use social media)
SELECT 'youth' AS age_group, social_code,
       COUNT(*) AS people,
       ROUND(AVG(depressed) * 100, 1) AS percent_depressed
FROM path_youth GROUP BY social_code
UNION ALL
SELECT 'adult', social_code, COUNT(*), ROUND(AVG(depressed) * 100, 1)
FROM path_adult GROUP BY social_code
ORDER BY age_group, social_code;

-- 5. percent depressed by sex and social media use (YRBS)
SELECT sex, frequent_social,
       COUNT(*) AS people,
       ROUND(AVG(depressed) * 100, 1) AS percent_depressed
FROM yrbs
WHERE sex IS NOT NULL
GROUP BY sex, frequent_social
ORDER BY sex, frequent_social;

-- 6. how depression is defined in each dataset, from the variable map
SELECT dataset, raw_column, question, recoding_rule
FROM variable_map
WHERE clean_variable = 'depressed';

-- 7. variables that are not available in every dataset
SELECT clean_variable, COUNT(*) AS datasets_with_it
FROM variable_map
WHERE status <> 'not available'
GROUP BY clean_variable
ORDER BY datasets_with_it, clean_variable;