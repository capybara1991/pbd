# seeder/seed.py
import os, re, random
from datetime import date, timedelta, datetime, time as dtime
from faker import Faker
import psycopg

APP_ENV = os.getenv("APP_ENV", "prod")
if APP_ENV.lower() != "dev":
    print("Seeder skipped (APP_ENV != dev)")
    raise SystemExit

SEED_COUNT = int(os.getenv("SEED_COUNT", 200))

PGHOST = os.getenv("PGHOST", "db")
PGDB   = os.getenv("PGDATABASE", "gym")
PGUSER = os.getenv("PGUSER", "app_admin")
PGPASS = os.getenv("PGPASSWORD", "app_admin_pass")

faker = Faker()

# ---------- helpers ----------
def table_exists(cur, name: str) -> bool:
    cur.execute("""
      SELECT 1 FROM information_schema.tables
      WHERE table_schema='public' AND table_name=%s
    """, (name,))
    return cur.fetchone() is not None

def rand_dt(start_days=-30, end_days=30):
    return date.today() + timedelta(days=random.randint(start_days, end_days))

def rand_ts(start_days=-10, end_days=30, min_hour=8, max_hour=21):
    base = rand_dt(start_days, end_days)
    hour = random.randint(min_hour, max_hour)
    minute = random.choice([0, 15, 30, 45])
    return datetime.combine(base, dtime(hour, minute))

def rand_time_range(start_hour=8, end_hour=21, min_hours=1, max_hours=2):
    sh = random.randint(start_hour, end_hour - max_hours)
    dur = random.randint(min_hours, max_hours)
    eh = min(sh + dur, 23)
    return dtime(sh, random.choice([0, 15, 30, 45])), dtime(eh, random.choice([0, 15, 30, 45]))

def chunks(lst, size=500):
    for i in range(0, len(lst), size):
        yield lst[i:i+size]

def fit(s: str | None, maxlen: int) -> str | None:
    if s is None:
        return None
    return s[:maxlen]

def fake_phone(maxlen=32) -> str:
    raw = faker.phone_number()
    norm = re.sub(r"[^0-9+]", "", raw)
    return fit(norm, maxlen)

def fake_address(maxlen=255) -> str:
    return fit(faker.address().replace("\n", ", "), maxlen)

# ---------- connect ----------
conn = psycopg.connect(
    host=PGHOST, dbname=PGDB, user=PGUSER, password=PGPASS, autocommit=True
)
cur = conn.cursor()

created = {}

# ---------- V1 core ----------
# member
if table_exists(cur, "member"):
    members = [
        (
            faker.first_name(),
            faker.last_name(),
            faker.date_of_birth(minimum_age=16, maximum_age=60),
            random.choice(["M", "F"]),
            faker.unique.email(),
            fake_phone(32),
            fake_address(255),
            faker.date_this_decade(),
        )
        for _ in range(SEED_COUNT)
    ]
    cur.executemany("""
        INSERT INTO member(first_name,last_name,dob,gender,email,phone,address,registration_date)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (email) DO NOTHING
    """, members)
    created["members"] = len(members)

# trainer
if table_exists(cur, "trainer"):
    trainer_cnt = max(1, SEED_COUNT // 10)
    trainers = [
        (
            faker.first_name(),
            faker.last_name(),
            faker.date_between("-3y"),
            random.choice(["Strength", "Yoga", "CrossFit", "Dance"]),
            faker.unique.email(),
            fake_phone(32),
        )
        for _ in range(trainer_cnt)
    ]
    cur.executemany("""
        INSERT INTO trainer(first_name,last_name,hire_date,specialty,email,phone)
        VALUES (%s,%s,%s,%s,%s,%s)
        ON CONFLICT (email) DO NOTHING
    """, trainers)
    created["trainers"] = len(trainers)

# room
room_ids = []
if table_exists(cur, "room"):
    rooms = [
        ("Yoga Studio A", "1st floor", 20),
        ("Weight Room", "1st floor", 25),
        ("Cardio Zone", "2nd floor", 18),
        ("Functional Area", "2nd floor", 16),
        ("Pilates Room", "1st floor", 12),
    ]
    cur.executemany("""
        INSERT INTO room(name,location,capacity)
        VALUES (%s,%s,%s)
        ON CONFLICT DO NOTHING
    """, rooms)
    cur.execute("SELECT room_id FROM room")
    room_ids = [r[0] for r in cur.fetchall()]
    created["rooms"] = len(room_ids)

# equipment
equip_ids = []
if table_exists(cur, "equipment") and room_ids:
    eq_names = [
        ("Treadmill", "Cardio"), ("Rowing Machine", "Cardio"),
        ("Stationary Bike", "Cardio"), ("Elliptical", "Cardio"),
        ("Bench Press", "Strength"), ("Squat Rack", "Strength"),
        ("Dumbbells Set", "Strength"), ("Kettlebell", "Strength"),
        ("Yoga Mat", "Flexibility"), ("Resistance Bands", "Flexibility")
    ]
    equipments = []
    for _ in range(len(room_ids) * 8):
        name, typ = random.choice(eq_names)
        equipments.append((
            name,
            typ,
            faker.date_between("-5y"),
            random.choice(["available","maintenance","broken"]),
            random.choice(room_ids)
        ))
    cur.executemany("""
        INSERT INTO equipment(name,type,purchase_date,status,room_id)
        VALUES (%s,%s,%s,%s,%s)
        ON CONFLICT DO NOTHING
    """, equipments)
    cur.execute("SELECT equipment_id FROM equipment")
    equip_ids = [r[0] for r in cur.fetchall()]
    created["equipment"] = len(equip_ids)

# exercise reference
exercise_ids = []
if table_exists(cur, "exercise"):
    exercises = [
        ("Squat", "Barbell back squat", "Legs"),
        ("Bench Press", "Flat barbell bench press", "Chest"),
        ("Deadlift", "Conventional deadlift", "Back"),
        ("Pull-up", "Bodyweight pull-ups", "Back"),
        ("Push-up", "Bodyweight push-ups", "Chest"),
        ("Plank", "Core isometric", "Core"),
        ("Lunge", "Forward lunges", "Legs"),
        ("Burpee", "Full-body conditioning", "Full"),
        ("Biceps Curl", "Dumbbell curls", "Arms"),
        ("Shoulder Press", "Overhead dumbbell press", "Shoulders"),
    ]
    cur.executemany("""
        INSERT INTO exercise(name,description,muscle_group)
        VALUES (%s,%s,%s)
        ON CONFLICT DO NOTHING
    """, exercises)
    cur.execute("SELECT exercise_id FROM exercise")
    exercise_ids = [r[0] for r in cur.fetchall()]
    created["exercises"] = len(exercise_ids)

# class
class_ids = []
if table_exists(cur, "class"):
    class_defs = [("Yoga Flow", 60), ("HIIT", 45), ("Pilates", 55), ("Zumba", 50)]
    for name, dur in class_defs:
        cur.execute("""
            INSERT INTO class(name,description,duration,difficulty_level)
            VALUES (%s,%s,%s,%s)
            ON CONFLICT DO NOTHING
        """, (name, f"{name} class", dur, random.choice(["Beginner","Intermediate","Advanced"])))
    cur.execute("SELECT class_id FROM class")
    class_ids = [r[0] for r in cur.fetchall()]
    created["classes"] = len(class_ids)

# class_schedule
schedule_rows = []
if table_exists(cur, "class_schedule") and class_ids and table_exists(cur, "trainer") and room_ids:
    # создадим часть слотов в прошлом, часть в будущем
    sched = [
        (
            random.choice(class_ids),
            random.choice([t for t in range(1, 1000000)])  # placeholder to avoid extra fetch here
        )
        for _ in range(max(1, len(class_ids) * 5))
    ]
    # нам нужны реальные trainer_id
    cur.execute("SELECT trainer_id FROM trainer")
    trainer_ids = [r[0] for r in cur.fetchall()]
    schedule_records = []
    for _ in range(max(1, len(class_ids) * 5)):
        schedule_records.append((
            random.choice(class_ids),
            random.choice(trainer_ids),
            random.choice(room_ids),
            rand_ts(-10, 30),
            random.choice([12, 15, 18])
        ))
    cur.executemany("""
        INSERT INTO class_schedule(class_id,trainer_id,room_id,start_time,max_participants)
        VALUES (%s,%s,%s,%s,%s)
    """, schedule_records)
    cur.execute("SELECT schedule_id, class_id, trainer_id, room_id, start_time, max_participants FROM class_schedule")
    schedule_rows = cur.fetchall()
    created["class_schedule"] = len(schedule_rows)

# personal_training_session
if table_exists(cur, "personal_training_session") and table_exists(cur, "member") and table_exists(cur, "trainer"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT trainer_id FROM trainer")
    trainer_ids = [r[0] for r in cur.fetchall()]
    pts_cnt = max(1, SEED_COUNT // 3)
    pts = [
        (
            random.choice(member_ids),
            random.choice(trainer_ids),
            rand_ts(-7, 21),
            random.choice([45, 60, 75, 90]),
            round(random.uniform(25, 80), 2),
        )
        for _ in range(pts_cnt)
    ]
    for batch in chunks(pts):
        cur.executemany("""
            INSERT INTO personal_training_session(member_id,trainer_id,session_date,duration,fee)
            VALUES (%s,%s,%s,%s,%s)
        """, batch)
    created["personal_training_session"] = len(pts)

# ---------- V2 business ----------
# role
role_ids = []
if table_exists(cur, "role"):
    roles = [
        ("manager",     "Управляющий залом"),
        ("reception",   "Администратор стойки"),
        ("cleaner",     "Сервис/уборка"),
        ("maintenance", "Техподдержка/ремонт"),
    ]
    cur.executemany("""
        INSERT INTO role(name, description)
        VALUES (%s, %s)
        ON CONFLICT (name) DO NOTHING
    """, roles)
    cur.execute("SELECT role_id FROM role")
    role_ids = [r[0] for r in cur.fetchall()]
    created["roles"] = len(role_ids)

# staff
if table_exists(cur, "staff") and role_ids:
    staff_cnt = max(1, SEED_COUNT // 20)
    staff_rows = [
        (
            faker.first_name(),
            faker.last_name(),
            faker.date_between("-2y"),
            faker.unique.email(),
            fake_phone(32),
            random.choice(role_ids),
        )
        for _ in range(staff_cnt)
    ]
    cur.executemany("""
        INSERT INTO staff(first_name,last_name,hire_date,email,phone,role_id)
        VALUES (%s,%s,%s,%s,%s,%s)
        ON CONFLICT (email) DO NOTHING
    """, staff_rows)
    created["staff"] = len(staff_rows)

# membership_type
mtp_ids = []
if table_exists(cur, "membership_type"):
    for m in [1, 3, 12]:
        cur.execute("""
            INSERT INTO membership_type(name,duration_months,price,description)
            VALUES (%s,%s,%s,%s)
            ON CONFLICT DO NOTHING
        """, (f"{m}-Month", m, m * 30, f"{m}-month plan"))
    cur.execute("SELECT membership_type_id FROM membership_type")
    mtp_ids = [r[0] for r in cur.fetchall()]
    created["membership_type"] = len(mtp_ids)

# subscription
sub_ids = []
if table_exists(cur, "subscription") and mtp_ids:
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    subs = [
        (
            mid,
            random.choice(mtp_ids),
            rand_dt(-180, -10),
            rand_dt(10, 365),
            random.choice(["active","paused","expired"]) if random.random() < 0.2 else "active",
        )
        for mid in member_ids
    ]
    for batch in chunks(subs):
        cur.executemany("""
            INSERT INTO subscription(member_id,membership_type_id,start_date,end_date,status)
            VALUES (%s,%s,%s,%s,%s)
        """, batch)
    cur.execute("SELECT subscription_id FROM subscription")
    sub_ids = [r[0] for r in cur.fetchall()]
    created["subscriptions"] = len(sub_ids)

# payment
if table_exists(cur, "payment") and sub_ids:
    payments = [
        (
            sid,
            rand_dt(-30, 0),
            round(random.uniform(30, 120), 2),
            random.choice(["cash", "card"]),
            faker.bothify("RCPT-####??"),
        )
        for sid in sub_ids
    ]
    for batch in chunks(payments):
        cur.executemany("""
            INSERT INTO payment(subscription_id,payment_date,amount,payment_method,receipt_number)
            VALUES (%s,%s,%s,%s,%s)
        """, batch)
    created["payments"] = len(payments)

# exercise_plan
plan_ids = []
if table_exists(cur, "exercise_plan"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    plan_cnt = max(1, len(member_ids) // 3)
    plans = [
        (
            random.choice(member_ids),
            rand_dt(-60, -7),
            rand_dt(7, 90),
            random.choice(["Lose fat","Build muscle","General fitness","Rehab","Performance"]),
        )
        for _ in range(plan_cnt)
    ]
    for batch in chunks(plans):
        cur.executemany("""
            INSERT INTO exercise_plan(member_id,start_date,end_date,goal)
            VALUES (%s,%s,%s,%s)
        """, batch)
    cur.execute("SELECT plan_id FROM exercise_plan")
    plan_ids = [r[0] for r in cur.fetchall()]
    created["exercise_plan"] = len(plan_ids)

# plan_exercise
if table_exists(cur, "plan_exercise") and plan_ids and exercise_ids:
    pe_rows = []
    for pid in random.sample(plan_ids, k=min(len(plan_ids), 3*SEED_COUNT//10)):
        for ex_id in random.sample(exercise_ids, k=min(len(exercise_ids), random.randint(3,6))):
            pe_rows.append((pid, ex_id, random.randint(3,5), random.choice([5,8,10,12]), random.choice([60,90,120])))
    for batch in chunks(pe_rows):
        cur.executemany("""
            INSERT INTO plan_exercise(plan_id,exercise_id,sets,reps,rest_interval)
            VALUES (%s,%s,%s,%s,%s)
        """, batch)
    created["plan_exercise"] = len(pe_rows)

# meal reference
meal_ids = []
if table_exists(cur, "meal"):
    meals = [
        ("Oatmeal & Berries", "Porridge with berries", 350),
        ("Chicken & Rice", "Grilled chicken breast with rice", 600),
        ("Salmon & Quinoa", "Baked salmon with quinoa", 700),
        ("Greek Yogurt", "Yogurt with honey and nuts", 300),
        ("Protein Shake", "Whey protein with banana", 250),
        ("Veggie Omelette", "Egg omelette with vegetables", 420),
        ("Pasta Bolognese", "Pasta with meat sauce", 750),
        ("Tuna Salad", "Tuna with greens and olive oil", 450),
        ("Apple", "Fresh apple", 95),
        ("Cottage Cheese", "Low-fat cottage cheese", 200),
    ]
    cur.executemany("""
        INSERT INTO meal(name,description,calories)
        VALUES (%s,%s,%s)
        ON CONFLICT DO NOTHING
    """, meals)
    cur.execute("SELECT meal_id FROM meal")
    meal_ids = [r[0] for r in cur.fetchall()]
    created["meals"] = len(meal_ids)

# nutrition_plan
nplan_ids = []
if table_exists(cur, "nutrition_plan"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    np_cnt = max(1, len(member_ids)//4)
    nplans = [
        (
            random.choice(member_ids),
            rand_dt(-30, -1),
            rand_dt(14, 60),
            random.choice([1800, 2000, 2200, 2500, 2800, 3000]),
        )
        for _ in range(np_cnt)
    ]
    for batch in chunks(nplans):
        cur.executemany("""
            INSERT INTO nutrition_plan(member_id,start_date,end_date,calories_target)
            VALUES (%s,%s,%s,%s)
        """, batch)
    cur.execute("SELECT nutrition_plan_id FROM nutrition_plan")
    nplan_ids = [r[0] for r in cur.fetchall()]
    created["nutrition_plans"] = len(nplan_ids)

# nutrition_plan_meal
if table_exists(cur, "nutrition_plan_meal") and nplan_ids and meal_ids:
    npm_rows = []
    for nid in nplan_ids:
        for (meal_time) in [dtime(8,0), dtime(13,0), dtime(19,0)]:
            npm_rows.append((nid, random.choice(meal_ids), meal_time))
    for batch in chunks(npm_rows):
        cur.executemany("""
            INSERT INTO nutrition_plan_meal(nutrition_plan_id,meal_id,meal_time)
            VALUES (%s,%s,%s)
        """, batch)
    created["nutrition_plan_meal"] = len(npm_rows)

# nutrition_log
if table_exists(cur, "nutrition_log") and meal_ids and table_exists(cur, "member"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    logs = []
    days_back = 7
    sample_members = random.sample(member_ids, k=min(len(member_ids), SEED_COUNT//2))
    for mid in sample_members:
        for d in range(days_back):
            if random.random() < 0.6:
                for _ in range(random.randint(1,3)):
                    logs.append((mid, date.today()-timedelta(days=d), random.choice(meal_ids), random.choice([1,1,2])))
    for batch in chunks(logs):
        cur.executemany("""
            INSERT INTO nutrition_log(member_id,date,meal_id,quantity)
            VALUES (%s,%s,%s,%s)
        """, batch)
    created["nutrition_log"] = len(logs)

# equipment_reservation
if table_exists(cur, "equipment_reservation") and equip_ids and table_exists(cur, "member"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    ers = []
    for _ in range(min(len(equip_ids), SEED_COUNT)):
        st, et = rand_time_range()
        ers.append((random.choice(member_ids), random.choice(equip_ids), rand_dt(0, 14), st, et))
    for batch in chunks(ers):
        cur.executemany("""
            INSERT INTO equipment_reservation(member_id,equipment_id,reservation_date,start_time,end_time)
            VALUES (%s,%s,%s,%s,%s)
        """, batch)
    created["equipment_reservation"] = len(ers)

# booking
booking_ids = []
if table_exists(cur, "booking") and schedule_rows and table_exists(cur, "member"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    bookings = []
    for (schedule_id, _cid, _tid, _rid, start_time, max_participants) in schedule_rows:
        n = min(max_participants, random.randint(5, max_participants))
        # уникальные члены на слот
        msel = random.sample(member_ids, k=min(len(member_ids), n))
        for mid in msel:
            bookings.append((mid, schedule_id, faker.date_time_between(start_time - timedelta(days=7), start_time), random.choice(["booked","cancelled","booked","booked"])))
    for batch in chunks(bookings):
        cur.executemany("""
            INSERT INTO booking(member_id,schedule_id,booking_date,status)
            VALUES (%s,%s,%s,%s)
        """, batch)
    cur.execute("SELECT booking_id, schedule_id FROM booking")
    booking_rows = cur.fetchall()
    booking_ids = [r[0] for r in booking_rows]
    created["bookings"] = len(booking_ids)

# attendance (для прошедших занятий и не отменённых)
if table_exists(cur, "attendance") and booking_ids and schedule_rows:
    # карта start_time по schedule_id
    start_map = {sid: st for (sid, _cid, _tid, _rid, st, _mp) in schedule_rows}
    att_rows = []
    for (bid, sid) in booking_rows:
        st = start_map.get(sid)
        if st and st < datetime.now() and random.random() < 0.8:
            cin = st - timedelta(minutes=random.randint(5,10))
            cout = st + timedelta(minutes=random.randint(45, 95))
            att_rows.append((bid, cin, cout))
    for batch in chunks(att_rows):
        cur.executemany("""
            INSERT INTO attendance(booking_id,check_in_time,check_out_time)
            VALUES (%s,%s,%s)
        """, batch)
    created["attendance"] = len(att_rows)

# feedback (о тренерах/классах/оборудовании)
if table_exists(cur, "feedback") and table_exists(cur, "member"):
    cur.execute("SELECT member_id FROM member")
    member_ids = [r[0] for r in cur.fetchall()]
    feedbacks = []
    for _ in range(SEED_COUNT):
        mid = random.choice(member_ids)
        target_type = random.choice(["trainer","class","equipment"])
        if target_type == "trainer" and table_exists(cur, "trainer"):
            cur.execute("SELECT trainer_id FROM trainer ORDER BY random() LIMIT 1")
            tid = cur.fetchone()[0]
            feedbacks.append((mid, "trainer", tid, random.randint(3,5), faker.sentence(), rand_dt(-14,0)))
        elif target_type == "class" and class_ids:
            cid = random.choice(class_ids)
            feedbacks.append((mid, "class", cid, random.randint(3,5), faker.sentence(), rand_dt(-14,0)))
        elif target_type == "equipment" and equip_ids:
            eid = random.choice(equip_ids)
            feedbacks.append((mid, "equipment", eid, random.randint(1,5), faker.sentence(), rand_dt(-14,0)))
    for batch in chunks(feedbacks):
        cur.executemany("""
            INSERT INTO feedback(member_id,target_type,target_id,rating,comments,date)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, batch)
    created["feedback"] = len(feedbacks)

# maintenance_record
if table_exists(cur, "maintenance_record") and equip_ids:
    mr = []
    for _ in range(max(1, len(equip_ids)//6)):
        mr.append((random.choice(equip_ids), rand_dt(-120, 0), faker.sentence(), round(random.uniform(10,200), 2)))
    for batch in chunks(mr):
        cur.executemany("""
            INSERT INTO maintenance_record(equipment_id,maintenance_date,description,cost)
            VALUES (%s,%s,%s,%s)
        """, batch)
    created["maintenance_record"] = len(mr)

print("✔ Seeder finished:", created)
