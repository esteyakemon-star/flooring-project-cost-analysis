-- Profit and margin for each project
WITH cost AS (
    SELECT project_id,
           SUM(amount_tk)                                              AS total_cost,
           SUM(CASE WHEN cost_type = 'Material'  THEN amount_tk END)   AS material,
           SUM(CASE WHEN cost_type = 'Labour'    THEN amount_tk END)   AS labour,
           SUM(CASE WHEN cost_type = 'Transport' THEN amount_tk END)   AS transport,
           SUM(sft_done)                                               AS sft_done,
           SUM(workers * ot_hours)                                     AS ot_man_hours
    FROM daily_costs
    GROUP BY project_id
)
SELECT p.project_id, p.project_name, p.floor_type, p.area_sft,
       p.area_sft * p.contract_rate_tk                                             AS revenue,
       ROUND(c.total_cost)                                                         AS total_cost,
       ROUND(p.area_sft * p.contract_rate_tk - c.total_cost)                       AS profit,
       ROUND(100.0 * (p.area_sft * p.contract_rate_tk - c.total_cost)
             / (p.area_sft * p.contract_rate_tk), 1)                               AS margin_pct,
       ROUND(c.material / c.sft_done, 1)                                           AS material_per_sft,
       ROUND(c.labour   / c.sft_done, 1)                                           AS labour_per_sft,
       ROUND(c.ot_man_hours)                                                       AS ot_man_hours
FROM projects p
JOIN cost c USING (project_id)
ORDER BY margin_pct;
