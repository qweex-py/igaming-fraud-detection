SELECT ip_address, COUNT(DISTINCT user_id) AS accounts
FROM transactions
WHERE ip_address IS NOT NULL
GROUP BY ip_address
HAVING COUNT(DISTINCT user_id) > 1
ORDER BY accounts DESC;

10.66.66.66	  20