SELECT card_last4, COUNT(DISTINCT user_id) AS accounts
FROM transactions
WHERE card_last4 IS NOT NULL
GROUP BY card_last4
HAVING COUNT(DISTINCT user_id) > 1
ORDER BY accounts DESC;