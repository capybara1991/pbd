/* V2 ─ бизнес-сущности, логи, индексы */

-- абонементы и платежи
CREATE TABLE IF NOT EXISTS membership_type (
    membership_type_id SERIAL PRIMARY KEY,
    name            VARCHAR(50),
    duration_months INT,
    price           DECIMAL(10,2),
    description     TEXT
);

CREATE TABLE IF NOT EXISTS subscription (
    subscription_id   SERIAL PRIMARY KEY,
    member_id         INT REFERENCES member(member_id) ON DELETE CASCADE,
    membership_type_id INT REFERENCES membership_type(membership_type_id),
    start_date DATE,
    end_date   DATE,
    status     VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS payment (
    payment_id      SERIAL PRIMARY KEY,
    subscription_id INT REFERENCES subscription(subscription_id) ON DELETE CASCADE,
    payment_date    DATE,
    amount          DECIMAL(10,2),
    payment_method  VARCHAR(50),
    receipt_number  VARCHAR(100)
);

-- планы тренировок
CREATE TABLE IF NOT EXISTS exercise_plan (
    plan_id    SERIAL PRIMARY KEY,
    member_id  INT REFERENCES member(member_id) ON DELETE CASCADE,
    start_date DATE,
    end_date   DATE,
    goal       VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS plan_exercise (
    plan_exercise_id SERIAL PRIMARY KEY,
    plan_id      INT REFERENCES exercise_plan(plan_id)   ON DELETE CASCADE,
    exercise_id  INT REFERENCES exercise(exercise_id),
    sets         INT,
    reps         INT,
    rest_interval INT
);

-- питание
CREATE TABLE IF NOT EXISTS meal (
    meal_id     SERIAL PRIMARY KEY,
    name        VARCHAR(100),
    description TEXT,
    calories    INT
);

CREATE TABLE IF NOT EXISTS nutrition_plan (
    nutrition_plan_id SERIAL PRIMARY KEY,
    member_id    INT REFERENCES member(member_id) ON DELETE CASCADE,
    start_date   DATE,
    end_date     DATE,
    calories_target INT
);

CREATE TABLE IF NOT EXISTS nutrition_plan_meal (
    id                SERIAL PRIMARY KEY,
    nutrition_plan_id INT REFERENCES nutrition_plan(nutrition_plan_id) ON DELETE CASCADE,
    meal_id           INT REFERENCES meal(meal_id),
    meal_time         TIME
);

CREATE TABLE IF NOT EXISTS nutrition_log (
    log_id     SERIAL PRIMARY KEY,
    member_id  INT REFERENCES member(member_id),
    date       DATE,
    meal_id    INT REFERENCES meal(meal_id),
    quantity   INT
);

-- бронирование/посещение
CREATE TABLE IF NOT EXISTS equipment_reservation (
    reservation_id SERIAL PRIMARY KEY,
    member_id   INT REFERENCES member(member_id),
    equipment_id INT REFERENCES equipment(equipment_id),
    reservation_date DATE,
    start_time  TIME,
    end_time    TIME
);

CREATE TABLE IF NOT EXISTS booking (
    booking_id   SERIAL PRIMARY KEY,
    member_id    INT REFERENCES member(member_id),
    schedule_id  INT REFERENCES class_schedule(schedule_id),
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status       VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS attendance (
    attendance_id SERIAL PRIMARY KEY,
    booking_id    INT REFERENCES booking(booking_id) ON DELETE CASCADE,
    check_in_time TIMESTAMP,
    check_out_time TIMESTAMP
);

-- прочее
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id SERIAL PRIMARY KEY,
    member_id   INT REFERENCES member(member_id),
    target_type VARCHAR(20),
    target_id   INT,
    rating      INT,
    comments    TEXT,
    date        DATE
);

CREATE TABLE IF NOT EXISTS maintenance_record (
    maintenance_id  SERIAL PRIMARY KEY,
    equipment_id    INT REFERENCES equipment(equipment_id),
    maintenance_date DATE,
    description     TEXT,
    cost            DECIMAL(10,2)
);

/* Индексы для типовых запросов */
CREATE INDEX IF NOT EXISTS idx_booking_member   ON booking(member_id);
CREATE INDEX IF NOT EXISTS idx_plan_member      ON exercise_plan(member_id);

ALTER TABLE membership_type
  ALTER COLUMN name SET NOT NULL,
  ALTER COLUMN duration_months SET NOT NULL,
  ALTER COLUMN price SET NOT NULL;

ALTER TABLE class
  ADD CONSTRAINT chk_class_duration CHECK (duration > 0) NOT VALID;
ALTER TABLE feedback
  ADD CONSTRAINT chk_feedback_rating CHECK (rating BETWEEN 1 AND 5) NOT VALID;

CREATE INDEX IF NOT EXISTS idx_booking_member         ON booking(member_id);
CREATE INDEX IF NOT EXISTS idx_booking_schedule       ON booking(schedule_id);
CREATE INDEX IF NOT EXISTS idx_payment_subscription   ON payment(subscription_id, payment_date);
CREATE INDEX IF NOT EXISTS idx_subscription_member    ON subscription(member_id);
CREATE INDEX IF NOT EXISTS idx_nutrition_log_member   ON nutrition_log(member_id, date);
CREATE INDEX IF NOT EXISTS idx_equipment_reservation  ON equipment_reservation(equipment_id, reservation_date);
