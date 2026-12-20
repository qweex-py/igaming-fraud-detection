SELECT user_id, COUNT(*) AS welcome_count
FROM bonuses
WHERE bonus_type = 'welcome'
GROUP BY user_id
HAVING COUNT(*) > 1
ORDER BY welcome_count DESC;

4910	2
4909	2
4908	2
4907	2
4906	2
4905	2
4904	2
4903	2
4902	2
4901	2