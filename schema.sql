CREATE TABLE IF NOT EXISTS dim_member (
    member_id SERIAL PRIMARY KEY,
    member_name VARCHAR(100) NOT NULL,
    membership_type VARCHAR(20) NOT NULL,
    card_number VARCHAR(50) NOT NULL UNIQUE,
    join_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_branch (
    branch_id SERIAL PRIMARY KEY,
    branch_name VARCHAR(100) NOT NULL UNIQUE,
    suburb VARCHAR(100) NOT NULL
);

CREATE TABLE if NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    day_name VARCHAR(50) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_holiday BOOLEAN NOT NULL 
);

CREATE TABLE IF NOT EXISTS fact_checkins (
    checkin_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES dim_member,
    branch_id INTEGER NOT NULL REFERENCES dim_branch,
    date_key INTEGER NOT NULL REFERENCES dim_date,
    checkin_time TIME NOT NULL
);