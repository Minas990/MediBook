from common.db import get_cursor

PLAN_COLUMNS = "plan_code, plan_name, coverage_percent, max_coverage"


def find_plan(plan_code):
    with get_cursor() as cur:
        cur.execute(
            f"SELECT {PLAN_COLUMNS} FROM insurance_plans WHERE plan_code = %s",
            (plan_code,),
        )
        return cur.fetchone()
