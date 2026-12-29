DROP TABLE IF EXISTS race_entry;   -- one row per car per Grand Prix since 2009
CREATE TABLE race_entry AS
SELECT year, round, constructorId AS team, driverId AS driver, positionNumber AS finish,
       gridPositionNumber AS grid, points, reasonRetired,
       CASE WHEN positionNumber = 1 THEN 1 ELSE 0 END AS win,
       CASE WHEN positionNumber <= 3 THEN 1 ELSE 0 END AS podium,
       CASE WHEN positionNumber IS NULL THEN 1 ELSE 0 END AS not_classified
FROM raw_results;

DROP TABLE IF EXISTS season_team;  -- one row per team per season
CREATE TABLE season_team AS
WITH r AS (SELECT year, team, SUM(win) wins, SUM(podium) podiums, AVG(not_classified)*100 dnf_pct,
                  SUM(CASE WHEN grid=1 THEN 1 ELSE 0 END) poles,
                  SUM(CASE WHEN grid=1 AND win=1 THEN 1 ELSE 0 END) wins_from_pole,
                  AVG(grid - finish) places_gained
           FROM race_entry GROUP BY 1,2),
     lead AS (SELECT year, MAX(points) champion_points FROM raw_constructor_standings GROUP BY 1)
SELECT r.year, r.team, c.positionNumber AS position, c.points, lead.champion_points - c.points AS gap_to_champion,
       CASE WHEN c.positionNumber=1 THEN 1 ELSE 0 END AS champion,
       wins, podiums, poles, wins_from_pole, ROUND(dnf_pct,1) dnf_pct, ROUND(places_gained,2) places_gained
FROM r JOIN raw_constructor_standings c ON c.year=r.year AND c.constructorId=r.team AND c.positionNumber IS NOT NULL
JOIN lead ON lead.year=r.year;

DROP TABLE IF EXISTS quali_gap;    -- each team's best qualifying position per race
CREATE TABLE quali_gap AS
SELECT year, round, constructorId AS team, MIN(positionNumber) AS best_quali FROM raw_qualifying GROUP BY 1,2,3;
