-- Cost by month and type, with the running total
SELECT strftime('%Y-%m', date)                        AS month,
       cost_type,
       ROUND(SUM(amount_tk))                          AS cost,
       ROUND(SUM(SUM(amount_tk)) OVER (
             PARTITION BY cost_type
             ORDER BY strftime('%Y-%m', date)))       AS running_total
FROM daily_costs
GROUP BY month, cost_type
ORDER BY month, cost DESC;
