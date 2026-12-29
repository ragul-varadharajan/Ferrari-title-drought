SELECT year, position, points, gap_to_champion, wins, poles, wins_from_pole, dnf_pct FROM season_team WHERE team='ferrari' ORDER BY year;
WITH x AS (SELECT CASE WHEN team='ferrari' THEN 'Ferrari' ELSE 'Champions' END who, * FROM season_team WHERE team='ferrari' OR champion=1)
SELECT who, ROUND(AVG(wins),1) wins, ROUND(AVG(poles),1) poles, ROUND(100.0*SUM(wins_from_pole)/SUM(poles),0) pole_to_win_pct,
       ROUND(AVG(dnf_pct),1) dnf_pct, ROUND(AVG(places_gained),2) places_gained FROM x GROUP BY who;
WITH x AS (SELECT q.best_quali, CASE WHEN q.team='ferrari' THEN 'Ferrari' ELSE 'Champions' END who
  FROM quali_gap q JOIN season_team s USING(year,team) WHERE q.team='ferrari' OR s.champion=1)
SELECT who, ROUND(AVG(best_quali),2) avg_best_quali, ROUND(100.0*AVG(best_quali=1),1) pole_quali_pct FROM x GROUP BY who;
