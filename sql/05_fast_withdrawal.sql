SELECT
    d.user_id,
    d.amount AS deposit_amount,
    d.transaction_date AS deposit_time,
    w.amount AS withdrawal_amount,
    w.transaction_date AS withdrawal_time,
    ROUND((julianday(w.transaction_date) - julianday(d.transaction_date)) * 24 * 60, 1) AS minutes_diff
FROM transactions d
JOIN transactions w
    ON d.user_id = w.user_id
WHERE d.transaction_type = 'deposit'
  AND w.transaction_type = 'withdrawal'
  AND w.transaction_date > d.transaction_date
  AND (julianday(w.transaction_date) - julianday(d.transaction_date)) * 24 * 60 <= 10
  AND w.amount >= d.amount * 0.9
ORDER BY minutes_diff ASC;

4923	36610.0	2026-12-05 10:08:37	37006.0	2026-12-05   10:09:14	0.6
785	     1074.0	2026-10-31 15:05:02	35369.0	2026-10-31   15:06:32	1.5
5000	45927.0	2026-10-21 23:45:00	43143.95 2026-10-21  23:47:00	2.0
4997	38584.0	2026-10-31 00:18:00	36773.16 2026-10-31  00:21:00	3.0
4998	10333.0	2026-10-26 00:12:00	10153.56 2026-10-26  00:15:00	3.0
4996	21379.0	2026-11-07 23:33:00	20590.8	2026-11-07   23:37:00	4.0
4999	15426.0	2026-10-18 23:54:00	15312.61 2026-10-18 23:59:00	5.0
295	    16689.0	2026-04-19 08:48:58	29780.0	2026-04-19  08:54:37	5.6
2486	14325.0	2026-05-14 03:43:31	21036.0	2026-05-14  03:49:26	5.9
3378	7335.0	2026-01-22 17:45:35	37382.0	2026-01-22  17:52:43	7.1
1949	6781.0	2026-07-06 21:06:27	12493.0	2026-07-06  21:14:52	8.4
1563	26298.0	2026-07-31 14:46:02	39485.0	2026-07-31  14:54:49	8.8