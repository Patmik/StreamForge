
CREATE TABLE IF NOT EXISTS door_plot_maping (
    door_id INTEGER,
    plot_id INTEGER,
    street_name VARCHAR(40),
    street_number INTEGER
);


CREATE temporary TABLE edges AS(
WITH first_corners AS (
SELECT
    plot_id,
    corner_x,
    corner_y
FROM plots
WHERE corner_id = 1
)
SELECT
    a1.plot_id,
    a1.street_name,
    a1.street_number,
    a1.corner_x AS x1,
    a1.corner_y AS y1,
    COALESCE(a2.corner_x, pw.corner_x) AS x2,
    COALESCE(a2.corner_y, pw.corner_y) AS y2
FROM plots a1
LEFT JOIN plots a2
    ON a1.plot_id = a2.plot_id
    AND a2.corner_id = a1.corner_id + 1
LEFT JOIN first_corners pw
    ON a1.plot_id = pw.plot_id
)
WITH DATA;

INSERT INTO door_plot_maping
(
    door_id,
    plot_id,
    street_name,
    street_number
)
SELECT
    p.door_id,
    e.plot_id,
    e.street_name,
    e.street_number
FROM doors p
JOIN edges e 
ON (p.y BETWEEN LEAST(e.y1, e.y2) AND GREATEST(e.y1, e.y2)) 
    AND p.x <= GREATEST(e.x1, e.x2) 
    AND p.x <=
        CASE
            WHEN e.y1 <> e.y2 THEN (e.x2 - e.x1) * (p.y - e.y1) / NULLIF((e.y2 - e.y1), 0) + e.x1
            ELSE e.x1
        END 
WHERE y1 <> y2 
GROUP by p.door_id, e.plot_id,e.street_name,e.street_number
HAVING COUNT(*) % 2 = 1
AND NOT EXISTS (
    SELECT 1
    FROM door_plot_maping m
    WHERE m.door_id = p.door_id
      AND m.plot_id = e.plot_id
);