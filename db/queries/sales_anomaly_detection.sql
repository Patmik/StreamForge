insert into sales_anomaly_flags
(
    id,
    date_,
    anomaly_flag 
)
with insert_data as 
(
select 
	row_number()over(order by date_ asc) as number, 
	cumulative_earnings
from sales_anomaly_data
),
maxs as (
select max(number) as maxs_number from insert_data
),
actual as(
select 
	1 as system_id,
	cumulative_earnings as actual_sum
from insert_data
where number = (select maxs_number from maxs)
),
base AS (
    SELECT 
        1 as system_id,
        number AS x,  
        cumulative_earnings AS y
    FROM insert_data
    where number < (select maxs_number from maxs)
),
stats AS (
    SELECT 
        system_id,
        COUNT(*) AS N, 
        SUM(x) AS sum_x,
        SUM(y) AS sum_y,
        SUM(x * y) AS sum_xy,
        SUM(x * x) AS sum_xx,
        MAX(x) AS last_x
    FROM base
    GROUP BY system_id
),
regression AS (
    SELECT 
        system_id,
        last_x,
        (N * sum_xy - sum_x * sum_y) / (N * sum_xx - sum_x * sum_x) AS slope_1,
        (sum_y - (N * sum_xy - sum_x * sum_y) / (N * sum_xx - sum_x * sum_x) * sum_x) / N AS intercept
    FROM stats
),
std_dev AS (
    SELECT 
        STDDEV_SAMP(y) as rolling_std_dev
    FROM base
),
final AS (
    SELECT 
        r.system_id,
        r.last_x + 1 AS predicted_number,
        (r.slope_1 * (r.last_x + 1) + r.intercept) AS predicted_sum,
        s.rolling_std_dev
    FROM regression as r
    cross JOIN std_dev as s 
  --  	ON r.system_id = s.system_id
),
compare_prediction as(
SELECT 
    f.system_id,
    f.predicted_number,
    f.predicted_sum,
    f.rolling_std_dev,
    ( a.actual_sum + 2 * f.rolling_std_dev) as upper_r,
    ( a.actual_sum - 2 * f.rolling_std_dev) as lower_r,
    CASE 
        WHEN f.predicted_sum >( a.actual_sum + 2 * f.rolling_std_dev) THEN 0
        when f.predicted_sum <( a.actual_sum - 2 * f.rolling_std_dev) THEN 0
        ELSE 1
    END AS status
FROM final as f
join actual as a
	on f.system_id = a.system_id
)
SELECT
	predicted_number as id, 
	NOW()::timestamp(0) as date_,
	cast(status as boolean) as anomaly_flag
from compare_prediction
ON CONFLICT (id) DO NOTHING;