/* V1 – ядро: люди, помещения, оборудование, упражнения,
   групповые/персональные занятия + первичные FK */

CREATE TABLE IF NOT EXISTS role (
    role_id      SERIAL PRIMARY KEY,
    name         VARCHAR(50) UNIQUE,
    description  TEXT
);

CREATE TABLE IF NOT EXISTS member (
    member_id         SERIAL PRIMARY KEY,
    first_name        VARCHAR(50) NOT NULL,
    last_name         VARCHAR(50) NOT NULL,
    dob               DATE        NOT NULL,
    gender            CHAR(1)     CHECK (gender IN ('M','F')),
    email             VARCHAR(100) UNIQUE,
    phone             VARCHAR(20),
    address           VARCHAR(255),
    registration_date DATE        DEFAULT CURRENT_DATE
);

CREATE TABLE IF NOT EXISTS trainer (
    trainer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50),
    last_name  VARCHAR(50),
    hire_date  DATE,
    specialty  VARCHAR(100),
    email      VARCHAR(100) UNIQUE,
    phone      VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS staff (
    staff_id   SERIAL PRIMARY KEY,
    first_name VARCHAR(50),
    last_name  VARCHAR(50),
    hire_date  DATE,
    email      VARCHAR(100) UNIQUE,
    phone      VARCHAR(20),
    role_id    INT
);

CREATE TABLE IF NOT EXISTS room (
    room_id  SERIAL PRIMARY KEY,
    name     VARCHAR(50),
    location VARCHAR(100),
    capacity INT
);

CREATE TABLE IF NOT EXISTS equipment (
    equipment_id  SERIAL PRIMARY KEY,
    name          VARCHAR(100),
    type          VARCHAR(50),
    purchase_date DATE,
    status        VARCHAR(20),
    room_id       INT
);

CREATE TABLE IF NOT EXISTS exercise (
    exercise_id  SERIAL PRIMARY KEY,
    name         VARCHAR(100),
    description  TEXT,
    muscle_group VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS class (
    class_id        SERIAL PRIMARY KEY,
    name            VARCHAR(100),
    description     TEXT,
    duration        INT,          -- минуты
    difficulty_level VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS class_schedule (
    schedule_id      SERIAL PRIMARY KEY,
    class_id         INT NOT NULL,
    trainer_id       INT NOT NULL,
    room_id          INT,
    start_time       TIMESTAMP NOT NULL,
    max_participants INT
);

CREATE TABLE IF NOT EXISTS personal_training_session (
    session_id   SERIAL PRIMARY KEY,
    member_id    INT NOT NULL,
    trainer_id   INT NOT NULL,
    session_date TIMESTAMP NOT NULL,
    duration     INT,
    fee          DECIMAL(10,2)
);

/* FK */
ALTER TABLE staff
      ADD CONSTRAINT fk_staff_role
      FOREIGN KEY (role_id) REFERENCES role(role_id);

ALTER TABLE equipment
      ADD CONSTRAINT fk_equipment_room
      FOREIGN KEY (room_id) REFERENCES room(room_id);

ALTER TABLE class_schedule
      ADD CONSTRAINT fk_cs_class   FOREIGN KEY (class_id)   REFERENCES class(class_id),
      ADD CONSTRAINT fk_cs_trainer FOREIGN KEY (trainer_id) REFERENCES trainer(trainer_id),
      ADD CONSTRAINT fk_cs_room    FOREIGN KEY (room_id)    REFERENCES room(room_id);

ALTER TABLE personal_training_session
      ADD CONSTRAINT fk_pts_member  FOREIGN KEY (member_id)  REFERENCES member(member_id),
      ADD CONSTRAINT fk_pts_trainer FOREIGN KEY (trainer_id) REFERENCES trainer(trainer_id);
