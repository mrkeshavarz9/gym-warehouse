from datetime import datetime, timedelta
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG(
    dag_id="gym_daily",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    catchup=False,

    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
    },
):

    load_branches = BashOperator(
        task_id="load_branches",
        bash_command="cd /opt/airflow/project && python load_dimensions.py branches",
    )

    load_members = BashOperator(
        task_id="load_members",
        bash_command="cd /opt/airflow/project && python load_dimensions.py members",
    )

    load_dates = BashOperator(
        task_id="load_dates",
        bash_command="cd /opt/airflow/project && python load_dimensions.py dates",
    )

    load_facts = BashOperator(
        task_id="load_facts",
        bash_command="cd /opt/airflow/project && python load_facts.py",
    )

    dbt_build = BashOperator(
        task_id = "dbt_build",
        bash_command="cd /opt/airflow/project/gym_dbt && dbt build",
    )

    [load_branches, load_members, load_dates] >> load_facts >> dbt_build