import sqlite3
import pandas as pd
from collections import defaultdict

DB_PATH = 'casino.db'
OUTPUT_CSV = 'risk_scores.csv'


WEIGHTS = {
    'device': 3,
    'card': 3,
    'ip': 2,
    'welcome_bonus': 2,
    'fast_withdrawal': 2
}

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

flags = defaultdict(set)

#device_id используется более чем одним пользователем
cur.execute('''
    SELECT DISTINCT user_id
    FROM users
    WHERE device_id IN (
        SELECT device_id
        FROM users
        WHERE device_id IS NOT NULL
        GROUP BY device_id
        HAVING COUNT(DISTINCT user_id) > 1
    )
''')
for (uid,) in cur.fetchall():
    flags[uid].add('device')

#одна карта используется более чем одним пользователем
cur.execute('''
    SELECT DISTINCT user_id
    FROM transactions
    WHERE card_last4 IN (
        SELECT card_last4
        FROM transactions
        WHERE card_last4 IS NOT NULL
        GROUP BY card_last4
        HAVING COUNT(DISTINCT user_id) > 1
    )
''')
for (uid,) in cur.fetchall():
    flags[uid].add('card')

#один IP используется более чем одним пользователем
cur.execute('''
    SELECT DISTINCT user_id
    FROM transactions
    WHERE ip_address IN (
        SELECT ip_address
        FROM transactions
        WHERE ip_address IS NOT NULL
        GROUP BY ip_address
        HAVING COUNT(DISTINCT user_id) > 1
    )
''')
for (uid,) in cur.fetchall():
    flags[uid].add('ip')

#Повторный welcome-бонус
cur.execute('''
    SELECT user_id
    FROM bonuses
    WHERE bonus_type = 'welcome'
    GROUP BY user_id
    HAVING COUNT(*) > 1
''')
for (uid,) in cur.fetchall():
    flags[uid].add('welcome_bonus')

#Быстрый вывод после депозита
cur.execute('''
    SELECT DISTINCT d.user_id
    FROM transactions d
    JOIN transactions w
        ON d.user_id = w.user_id
    WHERE d.transaction_type = 'deposit'
      AND w.transaction_type = 'withdrawal'
      AND w.transaction_date > d.transaction_date
      AND (julianday(w.transaction_date) - julianday(d.transaction_date)) * 24 * 60 <= 10
      AND w.amount >= d.amount * 0.9
''')
for (uid,) in cur.fetchall():
    flags[uid].add('fast_withdrawal')

conn.close()

# Собираем таблицу
rows = []
for uid, user_flags in flags.items():
    score = sum(WEIGHTS[f] for f in user_flags)
    rows.append({
        'user_id': uid,
        'flag_device': int('device' in user_flags),
        'flag_card': int('card' in user_flags),
        'flag_ip': int('ip' in user_flags),
        'flag_welcome_bonus': int('welcome_bonus' in user_flags),
        'flag_fast_withdrawal': int('fast_withdrawal' in user_flags),
        'risk_score': score,
        'flags_list': ', '.join(sorted(user_flags))
    })

df = pd.DataFrame(rows).sort_values('risk_score', ascending=False).reset_index(drop=True)
df.to_csv(OUTPUT_CSV, index=False)

print(f"Всего пользователей с флагами: {len(df)}")
print(f"Файл сохранён: {OUTPUT_CSV}")
print("\nТоп-20 по риск-скорингу:")
print(df.head(20).to_string(index=False))