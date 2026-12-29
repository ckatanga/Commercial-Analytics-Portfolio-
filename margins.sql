-- A shared field ID links the local survey grid to each budget.
-- Unit prices are held constant so the last column isolates yield variance.
SELECT m.field,
       ROUND(m.square_metres / 10000.0, 6) AS ha,
       b.plan_t_ha,
       b.forecast_t_ha,
       ROUND(b.cost_zmw_ha / b.price_zmw_t, 3) AS break_even_t_ha,
       ROUND(b.forecast_t_ha * b.price_zmw_t - b.cost_zmw_ha, 2) AS forecast_zmw_ha,
       ROUND(m.square_metres / 10000.0 *
              (b.plan_t_ha * b.price_zmw_t - b.cost_zmw_ha), 2) AS budget_zmw,
       ROUND(m.square_metres / 10000.0 *
              (b.forecast_t_ha * b.price_zmw_t - b.cost_zmw_ha), 2) AS forecast_zmw,
       ROUND(m.square_metres / 10000.0 *
              (b.forecast_t_ha - b.plan_t_ha) * b.price_zmw_t, 2) AS variance_zmw
FROM mapped AS m
JOIN budget AS b USING (field)
ORDER BY m.field;
