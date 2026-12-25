-- Material cost per sft against the average of the OTHER projects with the same floor type
WITH m AS (
    SELECT p.project_id, p.project_name, p.floor_type,
           SUM(CASE WHEN d.cost_type = 'Material' THEN d.amount_tk END) AS material,
           SUM(d.sft_done)                                              AS sft
    FROM projects p
    JOIN daily_costs d USING (project_id)
    GROUP BY p.project_id
)
SELECT a.project_name, a.floor_type,
       ROUND(a.material / a.sft, 1)                                              AS material_per_sft,
       ROUND(SUM(b.material) / SUM(b.sft), 1)                                    AS peer_average,
       ROUND(100.0 * (a.material / a.sft) / (SUM(b.material) / SUM(b.sft)) - 100, 1) AS pct_over_peers,
       ROUND(a.material - a.sft * SUM(b.material) / SUM(b.sft))                  AS extra_cost_tk
FROM m a
JOIN m b ON a.floor_type = b.floor_type AND a.project_id <> b.project_id
GROUP BY a.project_id
ORDER BY pct_over_peers DESC;
