-- Select database
USE earthquake_db;

-- Count total earthquake records
SELECT COUNT(*) FROM earthquakes;

-- Top 10 strongest earthquakes (magnitude)
SELECT * FROM earthquakes WHERE mag IS NOT NULL ORDER BY mag DESC LIMIT 10;

--  Top 10 deepest earthquakes (depth_km).
SELECT id, time, place, mag, depth_km FROM earthquakes WHERE depth_km IS NOT NULL ORDER BY depth_km DESC LIMIT 10;

-- Shallow earthquakes < 50 km and mag > 7.5
SELECT id, time, place, mag, magType, depth_km from earthquakes where depth_km < 50 and mag > 7.5 order by mag desc;

-- Average magnitude per magnitude type (magType)
SELECT magType, Avg(mag) as mag_average from earthquakes where mag is not null and magType is not null group by magType order by mag_average;

-- 6. Year with most earthquakes.
SELECT YEAR(time) AS earthquake_year,
COUNT(*) AS total_earthquakes
FROM earthquakes group by year(time) order by total_earthquakes DESC Limit 1;

-- 7. Month with highest number of earthquakes.
SELECT month(time) AS earthquake_month, monthname(time) AS earthquake_monthname,
COUNT(*) AS total_earthquakes
FROM earthquakes where time is not null group by month(time), monthname(time) order by total_earthquakes DESC Limit 1;

-- 8. Day of week with most earthquakes.
SELECT weekday(time) AS earthquake_week,
COUNT(*) AS total_earthquakes
FROM earthquakes where time is not null group by weekday(time) order by total_earthquakes DESC Limit 1;

-- 9. Count of earthquakes per hour of day.
SELECT hour(time) AS earthquake_hour,
COUNT(*) AS total_earthquakes
FROM earthquakes where time is not null group by hour(time) order by earthquake_hour ASC;
 
-- 10 Most active reporting network (net).
SELECT net,
COUNT(*) AS total_earthquakes
FROM earthquakes where net is not null group by net order by total_earthquakes DESC Limit 1;

-- Casualties & Economic Loss
-- 11. Top 5 places with highest casualties.
SELECT place,
COUNT(*) AS total_earthquakes
FROM earthquakes where place is not null group by place order by total_earthquakes DESC Limit 5;

-- 13 Average economic loss by alert level.
SELECT net, AVG(mag) AS average_magnitude FROM earthquakes WHERE net IS NOT NULL AND mag IS NOT NULL
GROUP BY net
ORDER BY average_magnitude DESC;

-- Event Type & Quality Metrics
-- 14.  Count of reviewed vs automatic earthquakes (status).
select status, count(*) As total_earthquakes from earthquakes where status is not null group by status order by total_earthquakes desc;

-- 15.  Count by earthquake type (type).
select type, count(*) As total_earthquakes from earthquakes where type is not null group by type order by total_earthquakes desc;

-- 16.  Number of earthquakes by data type (types).
select types, count(*) As total_earthquakes from earthquakes where types is not null group by types order by total_earthquakes desc;

-- 18.  Events with high station coverage (nst > threshold).
select id, place, nst from earthquakes where nst > 50 order by nst desc;

-- 19.  Number of tsunamis triggered per year.
select year(time) as earthquake_year, count(*) as total_tsunami from earthquakes
where tsunami = 1 and time is not null 
group by year(time) order by earthquake_year ASC;

-- 20.  Count earthquakes by alert levels (red, orange, etc.).
select status, count(*) as alert_count from earthquakes where status is not null group by status order by alert_count desc;

-- Tsunamis & Alerts
-- --21.Find the top 5 countries with the highest average magnitude of earthquakes in the             past 5 years  
select SUBSTRING_INDEX(place, ', ', -1) AS country, avg(mag) as average_mag, count(*) as total_earthquakes from earthquakes where time >= date_sub(CURDATE(), INTERVAL 5 YEAR) and place is not null and mag is not null and time is not null  group by country order by average_mag desc limit 5;

-- 22.Find countries that have experienced both shallow and deep earthquakes within the same month.
SELECT
    SUBSTRING_INDEX(place, ', ', -1) AS country,
    YEAR(time) AS earthquake_year,
    MONTH(time) AS earthquake_month,
    COUNT(CASE WHEN depth_km < 70 THEN 1 END) AS shallow_count,
    COUNT(CASE WHEN depth_km > 300 THEN 1 END) AS deep_count
FROM earthquakes
WHERE place IS NOT NULL
GROUP BY
    SUBSTRING_INDEX(place, ', ', -1),
    YEAR(time),
    MONTH(time)
HAVING shallow_count > 0
    AND deep_count > 0
ORDER BY
    earthquake_year,
    earthquake_month;

-- 23. Compute the year-over-year growth rate in the total number of earthquakes globally — MySQL
-- -- Growth Rate = ((Current Year Count - Previous Year Count) / Previous Year Count) * 100
SELECT
    YEAR(time) AS earthquake_year,
    COUNT(*) AS total_earthquakes,
    LAG(COUNT(*)) OVER (ORDER BY YEAR(time)) AS previous_year_count,
    ROUND(
        (
            COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY YEAR(time))
        ) * 100.0 /
        NULLIF(LAG(COUNT(*)) OVER (ORDER BY YEAR(time)), 0),
        2
    ) AS growth_rate_percentage
FROM earthquakes
GROUP BY YEAR(time)
ORDER BY earthquake_year;

-- 24. List the top 3 most seismically active regions based on earthquake frequency and average magnitude.

SELECT
    place AS region,
    COUNT(*) AS earthquake_frequency,
    ROUND(AVG(mag), 2) AS average_magnitude
FROM earthquakes
WHERE place IS NOT NULL
    AND mag IS NOT NULL
GROUP BY place
ORDER BY earthquake_frequency DESC,
         average_magnitude DESC
LIMIT 3;

-- Depth, Location & Distance-Based  Analysis.
-- Calculate the average earthquake depth for each country within ±5° latitude of the equator.
SELECT
    SUBSTRING_INDEX(place, ', ', -1) AS country,
    ROUND(AVG(depth_km), 2) AS average_depth,
    COUNT(*) AS total_earthquakes
FROM earthquakes
WHERE latitude BETWEEN -5 AND 5
    AND depth_km IS NOT NULL
    AND place IS NOT NULL
GROUP BY country
ORDER BY average_depth DESC;

-- 24. Identify countries having the highest ratio of shallow to deep earthquakes.

SELECT
    SUBSTRING_INDEX(place, ', ', -1) AS country,

    COUNT(CASE WHEN depth_km < 70 THEN 1 END) AS shallow_count,
    COUNT(CASE WHEN depth_km > 300 THEN 1 END) AS deep_count,
    ROUND(
        COUNT(CASE WHEN depth_km < 70 THEN 1 END) /
        NULLIF(COUNT(CASE WHEN depth_km > 300 THEN 1 END), 0),
        2
    ) AS shallow_deep_ratio
FROM earthquakes
WHERE place IS NOT NULL
    AND depth_km IS NOT NULL
GROUP BY country
HAVING deep_count > 0
ORDER BY shallow_deep_ratio DESC
LIMIT 1;

-- 27. Find the average magnitude difference between earthquakes with tsunami alerts and those without.

SELECT
    ROUND(AVG(CASE WHEN tsunami = 1 THEN mag END), 2)
        AS tsunami_alert_avg_magnitude,

    ROUND(AVG(CASE WHEN tsunami = 0 THEN mag END), 2)
        AS no_tsunami_alert_avg_magnitude,

    ROUND(
        AVG(CASE WHEN tsunami = 1 THEN mag END) -
        AVG(CASE WHEN tsunami = 0 THEN mag END),
        2
    ) AS average_magnitude_difference

FROM earthquakes
WHERE mag IS NOT NULL;

-- 28. Identify earthquake events with the lowest data reliability using gap and rms columns.

SELECT
    id,
    place,
    gap,
    rms,
    ROUND((gap + rms) / 2, 2) AS average_error_margin
FROM earthquakes
WHERE gap IS NOT NULL
    AND rms IS NOT NULL
ORDER BY average_error_margin DESC
LIMIT 10;

-- 30. Determine the regions with the highest frequency of deep-focus earthquakes (depth > 300 km).

SELECT
    place AS region,
    COUNT(*) AS deep_earthquake_frequency
FROM earthquakes
WHERE depth_km > 300
    AND place IS NOT NULL
GROUP BY region
ORDER BY deep_earthquake_frequency DESC
LIMIT 10;