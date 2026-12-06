# Gym Warehouse

[![tests](https://github.com/mrkeshavarz9/gym-warehouse/actions/workflows/tests.yml/badge.svg)](https://github.com/mrkeshavarz9/gym-warehouse/actions/workflows/tests.yml)

A data warehouse for a fictional chain of gyms in Sydney, Australia, with four branches and monthly and yearly memberships. It records every member check-in and answers the questions a gym manager asks about attendance. 🏋️

Check-ins are modelled as a **star schema** in **PostgreSQL**, loaded with **Python**, transformed and tested with **dbt**, orchestrated daily by **Apache Airflow**, and the Python code is covered by **pytest** unit tests that run on every push with **GitHub Actions**.

This project was built solo and from scratch, as a second pass over the full data-warehouse lifecycle after the [coffee-shop-warehouse](https://github.com/mrkeshavarz9/coffee-shop-warehouse) project.

Because there is no real gym behind it, a year of realistic check-ins (2025) is **generated with Python** using a fixed random seed, so every run produces exactly the same data.

---

## Business questions

The model was designed around four questions from the gym manager:

1. Which **hours** and **days of the week** are busiest at each branch?
2. Which **branch** gets the most visits **per member**?
3. Do **yearly** members come more often than **monthly** members?
4. Which members did **not come at all** in the last month?

Each question is answered by one dbt mart (see [Results](#results)).

---

## Tools

- **PostgreSQL 15**, running in **Docker** (Docker Compose)
- **Python**: `psycopg2` for loading, `python-dotenv` for settings and secrets
- **dbt Core 1.11** with the **dbt-postgres** adapter: sources, staging and mart models, data tests and documentation
- **Apache Airflow 3** (official Docker Compose setup) for scheduling and orchestration
- **pytest** for unit tests, and **GitHub Actions** for continuous integration (CI)
- **SQL**: joins across the star schema, `LEFT JOIN` for members with no activity, aggregation and normalisation
- **Git / GitHub**

---

## Data model

```
                 dim_member
                      |
   dim_branch --- fact_checkins --- dim_date
```

### Fact table

**`fact_checkins`**: grain is **one check-in by one member, at one branch, at one moment**.

| Column | Type | Notes |
|---|---|---|
| `checkin_id` | SERIAL | Surrogate key |
| `member_id` | INTEGER | → `dim_member` |
| `branch_id` | INTEGER | → `dim_branch` |
| `date_key` | INTEGER | → `dim_date` |
| `checkin_time` | TIME | Time of the check-in, e.g. `07:15` |

This is a **factless fact table**: it has no numeric measure such as an amount. Every row is an event, and the analysis counts rows.

### Dimension tables

| Table | Rows | Natural key | Main attributes |
|---|---|---|---|
| `dim_member` | 20 | `card_number` | name, `membership_type` (`monthly` or `yearly`), `join_date` |
| `dim_branch` | 4 | `branch_name` | suburb |
| `dim_date` | 365 | `date_key` (e.g. `20250104`) | day name, month, quarter, year, `is_weekend`, `is_holiday` (NSW public holidays 2025) |

---

## How it works

```
Python (load)                  dbt staging (views)       dbt marts (tables)
─────────────                  ───────────────────       ──────────────────
dim_branch       ──────────→   stg_branches       ──┐
dim_member       ──────────→   stg_members        ──┼──→  busiest_hours
dim_date         ──────────→   stg_dates          ──┤     branch_visits_per_member
fact_checkins    ──────────→   stg_checkins       ──┘     checkins_by_membership_type
                                                           inactive_members
```

### The Airflow DAG

The pipeline runs daily as the Airflow DAG **`gym_daily`**:

```
[load_branches] ──┐
[load_members]  ──┼──→ [load_facts] ──→ [dbt_build]
[load_dates]    ──┘
```

- The three dimensions load **in parallel**: they do not depend on each other.
- `load_facts` waits for **all three**. It reads branch and member IDs, and every `date_key` must already exist in `dim_date` because of the foreign key.
- `dbt_build` builds every model and runs every test. Because the marts are built by dbt itself, no separate report task is needed: if a test fails, the run is marked failed.
- Every task retries **2 times, 1 minute apart**.

### Loading (Python)

1. **`schema.sql`** creates the three dimension tables first, then `fact_checkins`, which references them.
2. **`load_dimensions.py <branches|members|dates>`** loads **one** dimension, chosen by a command-line argument, so each dimension can later run as a separate task in an orchestrator. An unknown argument stops the script with a clear error.
3. **`load_facts.py`** reads the real branch and member IDs from the database, generates one year of check-ins and loads them into `fact_checkins` (4,488 rows).

The check-in generator follows these rules:

| Rule | Value |
|---|---|
| Members per day | 12 to 16 on weekdays, 6 to 10 on weekends |
| Visits per member per day | At most one (members are picked with `random.sample`) |
| Branch | Random |
| Check-in time | Weighted towards 6–8 am and 5–7 pm; the gym is open from 5 am to 9 pm |
| Inactive members | `GYM-1019` and `GYM-1020` never check in, to exercise question 4 |

Shared code lives in **`db.py`**: `get_connection()` and `get_ids()`, which reads the list of IDs from any table.

### Transforming (dbt)

The dbt project lives in **`gym_dbt/`**:

- **Sources** (`models/sources.yml`) declare the four raw tables in the `public` schema.
- **Staging** models are one per source, with an explicit column list. Only staging reads sources; marts read staging through `ref()`.
- **Marts** answer the four business questions.
- Staging is materialized as **views** and marts as **tables**, set per folder in `dbt_project.yml`. dbt builds everything in the `analytics` schema.

---

## Testing and CI

Two kinds of tests protect the project, each guarding a different door:

| | dbt data tests | pytest unit tests |
|---|---|---|
| **What they check** | the **data** in the models | the **Python code** |
| **When they run** | with `dbt build` | on every `git push`, in GitHub Actions |
| **What they catch** | duplicated, missing or broken rows | mistakes in calculations and guards |

### dbt data tests (21 in total)

Tests come from two places: the **constraints in `schema.sql`** (every `PRIMARY KEY`, `UNIQUE` and `REFERENCES` has a matching dbt test, because dbt models have no constraints of their own) and **business rules** that the schema does not enforce.

| Test | Where |
|---|---|
| `unique` + `not_null` | the key of every staging model |
| `unique` | natural keys: `card_number`, `branch_name` |
| `relationships` | every `member_id`, `branch_id` and `date_key` in `stg_checkins` points to a real row |
| `accepted_values` | `membership_type` is only `monthly` or `yearly` |
| `unique` + `not_null` | the grain column of every single-column mart |
| singular test | `busiest_hours` has no duplicate *branch + day + hour* combination (`tests/assert_busiest_hours_grain.sql`) |

`dbt build` builds 8 models and runs 21 tests: **PASS=29**.

### Unit tests (`tests/`)

- **Date rows**: `build_date_row(day)` is tested with `@pytest.mark.parametrize` for a weekday holiday (Christmas), a Saturday and a Sunday, covering both weekend days and the leading zeros in `date_key`.
- **Unknown dimension guard**: `load_dimension("pizza", None)` must raise `ValueError`. `None` stands in for the database cursor, because the guard fires before any database work.
- **Check-in time**: because the time is random, the test checks a **rule** instead of an exact value: 1,000 generated times must all fall within opening hours (5 am to 9 pm).

Each test was checked by deliberately breaking the code (for example adding 3 am to the opening hours) and confirming that it turns red.

To keep the code testable without a database, calculations live in small functions (`build_date_row`, `load_dimension`, `pick_checkin_time`), and the database connection and `sys.argv` sit behind `if __name__ == "__main__":`, so importing a module in a test never connects to PostgreSQL.

### Continuous integration (`.github/workflows/tests.yml`)

On every push, GitHub Actions starts a clean Linux machine, installs Python 3.13 and the packages in `requirements.txt`, and runs `pytest`.

---

## Design decisions

- **Check-in time lives in the fact, not in `dim_date`.** `dim_date` has one row per day. Several members check in on the same day at different times, so the time belongs to each check-in. Putting minutes into the date dimension would have needed over half a million rows.
- **Natural keys protect the dimensions.** Each dimension has a `SERIAL` surrogate key for joins and a `UNIQUE` natural key (`card_number`, `branch_name`, `date_key`). `INSERT ... ON CONFLICT (natural key) DO NOTHING` makes every dimension load **idempotent**.
- **The fact load is a full refresh.** A check-in has no natural key, so `ON CONFLICT` cannot detect duplicates. Instead `load_facts.py` runs `TRUNCATE ... RESTART IDENTITY` and regenerates the same rows from `random.seed(42)`, so running it twice still gives exactly 4,488 rows.
- **IDs are read from the database, never hard-coded.** Inactive members are excluded by their `card_number`, not by an ID that the database might assign differently.
- **Inactive members are counted with `LEFT JOIN`.** A plain `JOIN` silently drops members with no check-ins, which would shrink the denominator and inflate the averages. Marts that count members start from `stg_members`, use `LEFT JOIN` to check-ins, count members from the member table and count check-ins with `COUNT(checkin_id)` instead of `COUNT(*)`.
- **The date filter for question 4 sits in the `ON` clause.** Filtering December in `WHERE` would turn the `LEFT JOIN` back into an inner join, because the inactive members' `date_key` is `NULL`. The filter was checked by temporarily narrowing it to a single day (Christmas), which correctly listed four extra members.
- **Every report is checked against the total.** Check-ins summed across branches and across membership types both equal 4,488, confirming that no join lost or duplicated rows.
- **No secrets in the repository.** `db.py` and `gym_dbt/profiles.yml` read the database host, port and password from environment variables, with local defaults for host and port but no default for the password.

---

## Results

**Question 1: busiest hours per branch** (`busiest_hours`, top 5)

| branch_name | day_name | hour | checkins |
|---|---|---|---|
| Bondi Beach | Tuesday | 7 | 40 |
| Parramatta Central | Thursday | 7 | 34 |
| Chatswood Plaza | Monday | 6 | 33 |
| Manly Wharf | Friday | 17 | 32 |
| Manly Wharf | Thursday | 7 | 32 |

All the busiest slots are weekday mornings (6–7 am) or evenings (5–6 pm).

**Question 2: visits per member, by branch** (`branch_visits_per_member`)

| branch_name | checkins | members | checkins_per_member |
|---|---|---|---|
| Chatswood Plaza | 1,180 | 18 | 65.56 |
| Manly Wharf | 1,123 | 18 | 62.39 |
| Bondi Beach | 1,113 | 18 | 61.83 |
| Parramatta Central | 1,072 | 18 | 59.56 |

**Question 3: monthly vs yearly members** (`checkins_by_membership_type`)

| membership_type | members | checkins | checkins_per_member |
|---|---|---|---|
| yearly | 10 | 2,245 | 224.5 |
| monthly | 10 | 2,243 | 224.3 |

Both groups visit at almost the same rate, as expected from data in which every active member is equally likely to visit.

**Question 4: members with no check-ins in December 2025** (`inactive_members`)

| member_name | card_number | membership_type |
|---|---|---|
| Ethan Hall | GYM-1020 | yearly |
| Zoe Clark | GYM-1019 | monthly |

Because the branch for each check-in is chosen at random, the differences between branches and membership types are small. With real data, the same models would show the real differences.

---

## Setup

Requirements: Docker Desktop, Python 3 with the packages in `requirements.txt`, and a separate Python environment with `dbt-core` and `dbt-postgres` 1.11.

### 1. Database

```bash
cp .env.example .env          # set POSTGRES_PASSWORD
docker compose up -d          # PostgreSQL on port 5434

# Create the tables (PowerShell)
Get-Content schema.sql | docker compose exec -T postgres psql -U gym_admin -d gym_db
```

### 2. Load the data

```bash
pip install -r requirements.txt
python load_dimensions.py branches
python load_dimensions.py members
python load_dimensions.py dates
python load_facts.py
```

### 3. Build and test with dbt

dbt does not read `.env`, so the password must be set in the shell:

```powershell
conda activate dbt
$env:POSTGRES_PASSWORD = "<your password>"
cd gym_dbt
dbt debug          # should end with "All checks passed!"
dbt build          # 8 models and 21 tests
```

### 4. Airflow

```bash
cd airflow

# airflow/.env (git-ignored) should contain:
#   AIRFLOW_UID=50000
#   _PIP_ADDITIONAL_REQUIREMENTS=python-dotenv dbt-core~=1.11.0 dbt-postgres~=1.11.0

docker compose up airflow-init     # first time only
docker compose up -d
```

Open `http://localhost:8080`, unpause **`gym_daily`** and trigger it.

Changes made to the official Airflow `docker-compose.yaml`:
- the project folder is mounted into the containers at `/opt/airflow/project`
- the project `.env` is added to the shared `env_file` list, so the containers receive the database password
- `DB_HOST: host.docker.internal` and `DB_PORT: '5434'` are added to the shared environment, because inside a container `127.0.0.1` means the container itself
- example DAGs are switched off

The setup was reused from the coffee-shop-warehouse project; only the database port changed.

### 5. Unit tests

```bash
pytest -v
```

`pytest.ini` tells pytest to look only in `tests/` and to import modules from the project folder.

---

## Project structure

```
gym-warehouse/
├── docker-compose.yaml        # PostgreSQL 15 on port 5434
├── schema.sql                 # star schema: 3 dimensions + fact_checkins
├── db.py                      # get_connection, get_ids
├── load_dimensions.py         # loads one dimension per run (idempotent)
├── load_facts.py              # generates and loads check-ins (full refresh)
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
├── tests/
│   ├── test_load_dimensions.py
│   └── test_load_facts.py
├── .github/workflows/
│   └── tests.yml              # GitHub Actions: run pytest on every push
├── airflow/
│   ├── docker-compose.yaml    # official Airflow 3 setup, with the changes above
│   └── dags/
│       └── gym_daily.py
└── gym_dbt/
    ├── dbt_project.yml        # views for staging, tables for marts
    ├── profiles.yml           # connection via environment variables (no secrets)
    ├── models/
    │   ├── sources.yml
    │   ├── staging/           # 4 staging views + tests
    │   └── marts/             # 4 marts + grain tests and descriptions
    └── tests/
        └── assert_busiest_hours_grain.sql
```

---

## Next steps

- Load check-ins **incrementally** by date instead of a full refresh
- Make "the last month" in `inactive_members` relative to the latest date in the data instead of a fixed December 2025
- Run `dbt build` against a test database in CI
