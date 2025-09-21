CREATE TABLE IF NOT EXISTS misspelled_street_maping (
    street_id INTEGER,
    potentially_misspelled_street_name VARCHAR(40),
    street_name VARCHAR(40),
    similarity_score FLOAT
);

CREATE temporary TABLE street_trigrams_from_person_address AS 
(
    SELECT 
        person_id,
        street_name,
        TRIM(TRAILING FROM LOWER(street_name)) AS normalized_name,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 1 FOR 2) AS bigram_1,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 2 FOR 2) AS bigram_2,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 3 FOR 2) AS bigram_3,        
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 1 FOR 3) AS trigram_1,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 2 FOR 3) AS trigram_2,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 3 FOR 3) AS trigram_3   
    FROM person_address
)with data;



CREATE temporary TABLE street_vectors_from_person_address AS
(
    SELECT 
        person_id, 
        street_name,
        trigram, 
        COUNT(*) AS frequency
    FROM (
        SELECT person_id, street_name, bigram_1 AS trigram FROM street_trigrams_from_person_address
        UNION ALL
        SELECT person_id, street_name, bigram_2 FROM street_trigrams_from_person_address
        UNION ALL
        SELECT person_id, street_name, bigram_3 FROM street_trigrams_from_person_address
        UNION ALL
        SELECT person_id, street_name, trigram_1 FROM street_trigrams_from_person_address
        UNION ALL
        SELECT person_id, street_name, trigram_2 FROM street_trigrams_from_person_address
        UNION ALL
        SELECT person_id, street_name, trigram_3 FROM street_trigrams_from_person_address
    ) t
    WHERE trigram IS NOT NULL
    GROUP BY person_id, street_name, trigram
) WITH DATA;


CREATE temporary TABLE street_trigrams_from_street_names AS 
(
    SELECT 
        street_id,
        street_name,
        TRIM(TRAILING FROM LOWER(street_name)) AS normalized_name,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 1 FOR 2) AS bigram_1,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 2 FOR 2) AS bigram_2,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 3 FOR 2) AS bigram_3,        
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 1 FOR 3) AS trigram_1,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 2 FOR 3) AS trigram_2,
        SUBSTRING((TRIM(TRAILING FROM LOWER(street_name))) FROM 3 FOR 3) AS trigram_3   
    FROM street_names
)with data;



CREATE temporary TABLE street_vectors_from_street_names AS
(
    SELECT 
        street_id, 
        street_name,
        trigram, 
        COUNT(*) AS frequency
    FROM (
        SELECT street_id, street_name, bigram_1 AS trigram FROM street_trigrams_from_street_names
        UNION ALL
        SELECT street_id, street_name, bigram_2 FROM street_trigrams_from_street_names
        UNION ALL
        SELECT street_id, street_name, bigram_3 FROM street_trigrams_from_street_names
        UNION ALL
        SELECT street_id, street_name, trigram_1 FROM street_trigrams_from_street_names
        UNION ALL
        SELECT street_id, street_name, trigram_2 FROM street_trigrams_from_street_names
        UNION ALL
        SELECT street_id, street_name, trigram_3 FROM street_trigrams_from_street_names
    ) t
    WHERE trigram IS NOT NULL
    GROUP BY street_id, street_name, trigram
) WITH DATA;



INSERT INTO misspelled_street_maping
(
    street_id,
    potentially_misspelled_street_name,
    street_name,
    similarity_score
)
SELECT 
	b.street_id,
    a.street_name AS potentially_misspelled_street_name, 
    b.street_name AS street_name, 
    (COUNT(*) * 1.0) / (SQRT(a.total_trigrams) * SQRT(b.total_trigrams)) AS similarity_score
FROM (
    SELECT person_id, street_name, trigram, frequency, 
           SUM(frequency) OVER (PARTITION BY person_id) AS total_trigrams
    FROM street_vectors_from_person_address
    ) a
JOIN (
    SELECT street_id, street_name, trigram, frequency, 
           SUM(frequency) OVER (PARTITION BY street_id) AS total_trigrams
    FROM street_vectors_from_street_names
    ) b
ON a.trigram = b.trigram
GROUP BY a.street_name, b.street_name, a.total_trigrams, b.total_trigrams,b.street_id
HAVING (COUNT(*) * 1.0) / (SQRT(a.total_trigrams) * SQRT(b.total_trigrams)) > 0.7  
AND NOT EXISTS (
    SELECT 1
    FROM misspelled_street_maping m
    WHERE m.potentially_misspelled_street_name = a.street_name
      AND m.street_id = b.street_id
);
