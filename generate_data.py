import sqlite3
import random
from datetime import datetime, timedelta
import string
import itertools

conn = sqlite3.connect('casino.db')
conn.execute('PRAGMA foreign_keys = ON')
cur = conn.cursor()

cur.execute('DROP TABLE IF EXISTS bonuses')
cur.execute('DROP TABLE IF EXISTS transactions')
cur.execute('DROP TABLE IF EXISTS users')

# СОЗДАНИЕ ТАБЛИЦ
cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        user_name TEXT,
        date_of_authorization DATETIME NOT NULL,
        email TEXT,
        ip_address TEXT NOT NULL,
        country TEXT,
        device_id TEXT,
        status TEXT
    )
''')

cur.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY,
        user_id INTEGER REFERENCES users(user_id),
        amount REAL,
        card_last4 TEXT,
        ip_address TEXT,
        payment_method TEXT,
        transaction_type TEXT,
        transaction_date DATETIME
    )
''')

cur.execute('''
    CREATE TABLE IF NOT EXISTS bonuses (
        bonus_id INTEGER PRIMARY KEY,
        bonus_type TEXT,
        amount REAL,
        user_id INTEGER REFERENCES users(user_id),
        date DATETIME,
        status TEXT
    )
''')
conn.commit()

# --- ФРОД-ГРУППЫ (user_id) ---
FRAUD_DEVICE_USERS = set(range(4961, 4981))
FRAUD_CARD_USERS = set(range(4981, 4996))
FRAUD_FAST_USERS = set(range(4996, 5001))
FRAUD_IP = "10.66.66.66"


def generate_users():
    def user_name():
        patterns = [
            "{adj}{noun}{num}", "{adj}_{noun}", "xX{adj}{noun}Xx",
            "{noun}{num}", "{adj}{noun}{num}", "{adj}{noun}_{tag}",
            "{adj}.{noun}", "{noun}The{adj}",
        ]
        adjectives = ["Dark", "Neon", "Cyber", "Silent", "Swift", "Frost", "Iron",
                      "Shadow", "Crimson", "Golden", "Wild", "Lunar", "Toxic", "Epic"]
        nouns = ["Wolf", "Tiger", "Dragon", "Phoenix", "Ninja", "Ghost", "Raven",
                 "Falcon", "Viper", "Knight", "Mage", "Hunter", "Samurai", "Fox"]
        tags = ["Pro", "GG", "YT", "TV", "X", "Max", "01", "77", "99"]
        nums = list("0123456789")

        def generate_one():
            return random.choice(patterns).format(
                adj=random.choice(adjectives),
                noun=random.choice(nouns),
                num=random.randint(1, 9999),
                tag=random.choice(tags),
            ) + random.choice(nums)

        return generate_one()

    def random_ip():
        return ".".join(str(random.randint(0, 255)) for _ in range(4))

    def date_authorization():
        return datetime(
            year=2026,
            month=random.randint(1, 12),
            day=random.randint(1, 28),
            hour=random.randint(0, 23),
            minute=random.randint(0, 59),
            second=random.randint(0, 59),
        )

    email_counter = itertools.count(534)

    def email():
        name = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
        domain = random.choice(["gmail.com", "yandex.ru", "mail.ru", "outlook.com"])
        return f"user{next(email_counter)}{name}@{domain}"

    def country():
        countries = [
            "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
            "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
            "PL", "PT", "RO", "SK", "SI", "ES", "SE", "US", "AU", "GE", "KZ"
        ]
        return random.choice(countries)

    def device_id():
        return str(random.randint(1000000, 9999999))

    def status():
        return random.choices(["active", "inactive", "blocked"], weights=[65, 30, 5])[0]

    # 4960 чистых
    for _ in range(4960):
        cur.execute('''
            INSERT INTO users (user_name, date_of_authorization, email, ip_address, country, device_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_name(), date_authorization(), email(), random_ip(), country(), device_id(), status()))

    # 40 с одинаковым device_id (группа A, 4961–5000)
    for _ in range(40):
        cur.execute('''
            INSERT INTO users (user_name, date_of_authorization, email, ip_address, country, device_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_name(), date_authorization(), email(), random_ip(), country(), "4859902", status()))

    conn.commit()


def create_transactions():
    def get_random_uid():
        rid = random.randint(1, 5000)
        cur.execute('SELECT user_id FROM users WHERE user_id = ?', (rid,))
        row = cur.fetchone()
        return row[0] if row else None

    def amount():
        return random.randint(500, 50000)

    def random_card():
        return f"{random.randint(0, 9999):04d}"

    def payment_method():
        return random.choices(
            ["card", "crypto", "e_wallet", "bank_transfer"],
            weights=[60, 20, 10, 10]
        )[0]

    def transaction_type():
        return random.choices(["deposit", "withdrawal"], weights=[70, 30])[0]

    def transaction_date(uid):
        cur.execute('SELECT date_of_authorization FROM users WHERE user_id = ?', (uid,))
        row = cur.fetchone()
        if row is None:
            return None
        dt = datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S')
        return dt + timedelta(
            days=random.randint(1, 28),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59),
        )

    def ip_address(uid):
        if random.random() < 0.9:
            cur.execute('SELECT ip_address FROM users WHERE user_id = ?', (uid,))
            row = cur.fetchone()
            return row[0] if row else None
        return ".".join(str(random.randint(0, 255)) for _ in range(4))

    # Карта привязана к пользователю
    user_cards = {}
    cur.execute('SELECT user_id FROM users')
    for (uid,) in cur.fetchall():
        if uid in FRAUD_CARD_USERS:
            user_cards[uid] = "4242"
        else:
            user_cards[uid] = random_card()

    INSERT_SQL = '''
        INSERT INTO transactions (user_id, amount, card_last4, ip_address, payment_method, transaction_type, transaction_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''


    count = 0
    while count < 30000:
        uid = get_random_uid()
        if uid is None or uid in FRAUD_FAST_USERS:
            continue

        method = payment_method()
        card = user_cards[uid] if method == "card" else None

        if uid in FRAUD_DEVICE_USERS:
            ip = FRAUD_IP
        else:
            ip = ip_address(uid)

        cur.execute(INSERT_SQL, (
            uid, amount(), card, ip, method,
            transaction_type(), transaction_date(uid)
        ))
        count += 1


    for uid in FRAUD_FAST_USERS:
        dep_amount = amount()
        dep_date = datetime(2026, 10, 13, 23, 23) + timedelta(
            days=random.randint(0, 30),
            minutes=random.randint(0, 60)
        )
        method = "card"
        card = user_cards[uid]
        ip = ip_address(uid)

        # депозит
        cur.execute(INSERT_SQL, (
            uid, dep_amount, card, ip, method, 'deposit', dep_date
        ))

        # вывод через 2–5 минут, сумма 90–100% депозита
        wd_amount = round(dep_amount * random.uniform(0.9, 1.0), 2)
        wd_date = dep_date + timedelta(minutes=random.randint(2, 5))
        cur.execute(INSERT_SQL, (
            uid, wd_amount, card, ip, method, 'withdrawal', wd_date
        ))

    conn.commit()


generate_users()
create_transactions()

FRAUD_BONUS_USERS = set(range(4901, 4911))  # 10 пользователей с повторным welcome

def create_bonuses():
    cur.execute('SELECT user_id, date_of_authorization FROM users')
    users = cur.fetchall()

    INSERT_BONUS = '''
        INSERT INTO bonuses (bonus_type, amount, user_id, date, status)
        VALUES (?, ?, ?, ?, ?)
    '''

    def bonus_date(reg_date_str, min_days=1, max_days=30):
        dt = datetime.strptime(reg_date_str, '%Y-%m-%d %H:%M:%S')
        return dt + timedelta(
            days=random.randint(min_days, max_days),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )

    for uid, reg_date in users:
        if uid in FRAUD_BONUS_USERS:
            # Два welcome-бонуса: первый через 1–7 дней, второй через 15–45 дней после первого
            first_date = bonus_date(reg_date, 1, 7)
            second_date = first_date + timedelta(days=random.randint(15, 45))
            cur.execute(INSERT_BONUS, (
                'welcome', random.randint(500, 5000), uid,
                first_date.strftime('%Y-%m-%d %H:%M:%S'), 'used'
            ))
            cur.execute(INSERT_BONUS, (
                'welcome', random.randint(500, 5000), uid,
                second_date.strftime('%Y-%m-%d %H:%M:%S'), 'used'
            ))
        else:
            # 60% чистых получают один бонус
            if random.random() < 0.6:
                btype = random.choices(
                    ['welcome', 'deposit_match', 'free_spin'],
                    weights=[60, 30, 10]
                )[0]
                if btype == 'welcome':
                    amt = random.randint(500, 5000)
                elif btype == 'deposit_match':
                    amt = random.randint(100, 3000)
                else:
                    amt = random.randint(50, 500)
                status = random.choices(['issued', 'used', 'expired'], weights=[30, 50, 20])[0]
                cur.execute(INSERT_BONUS, (
                    btype, amt, uid,
                    bonus_date(reg_date).strftime('%Y-%m-%d %H:%M:%S'),
                    status
                ))

    conn.commit()

create_bonuses()

