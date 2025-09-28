import mysql.connector
from typing import List,TypedDict
from contextlib import contextmanager


from logger_setup import setup_logger

logger=setup_logger('db_helper', 'server.log')
logger.info("\n")


class SummaryRow(TypedDict):
    category: str
    total: float


@contextmanager
def get_db_cursor(commit=False):
    connection=mysql.connector.connect(
            host="localhost",
            user="root",
            password="Tabish@123",
            database="expense_manager"
    )
       
    cursor=connection.cursor(dictionary=True)
    yield cursor

    if commit:
        connection.commit()

    

    cursor.close()
    connection.close()

def fetch_all_records():
    with get_db_cursor() as cursor:
        cursor.execute("select * from expenses")
        expenses=cursor.fetchall()
        for expense in expenses:
            print(expense) 


def fetch_expenses_for_date(expense_date):
    logger.info(f"Fetching expenses for date: {expense_date}")
    with get_db_cursor() as cursor:
        cursor.execute("select * from expenses where expense_date = %s",(expense_date,))
        expenses=cursor.fetchall()
        return expenses


def insert_expense(expense_date,amount,category,notes):
    logger.info(f"Inserting expense: {expense_date}, {amount}, {category}, {notes}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("insert into expenses (expense_date,amount,category,notes) values (%s,%s,%s,%s)",(expense_date,amount,category,notes))


def delete_expense_for_date(expense_date):
    logger.info(f"Deleting expenses for date: {expense_date}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("delete from expenses where expense_date = %s",(expense_date,))    


def fetch_data_summary(start_date, end_date) -> List[SummaryRow]:
    logger.info(f"Fetching expense summary from {start_date} to {end_date}")
    with get_db_cursor() as cursor:
        cursor.execute(
            '''
            SELECT category, SUM(amount) AS total 
            FROM expenses 
            WHERE expense_date BETWEEN %s AND %s 
            GROUP BY category;
            ''',
            (start_date, end_date)
        )
        raw_data = cursor.fetchall()  # Could be list of dicts or tuples

        # 🔒 Safe fix: Convert each row to a real dict explicitly
        converted_data: List[SummaryRow] = []
        for row in raw_data:
            # If you're using a dict cursor, row is already a dict
            # But just in case it's a tuple, handle both:
            if isinstance(row, dict):
                converted_data.append({
                    "category": row["category"], # type: ignore
                    "total": float(row["total"]) # type: ignore
                })
            else:
                # fallback for tuple (e.g., ('Food', 1200.0))
                converted_data.append({
                    "category": row[0], # type: ignore
                    "total": float(row[1]) # type: ignore
                })

        return converted_data    


def fetch_monthly_expense_summary():
    logger.info(f"fetch_expense_summary_by_months")
    with get_db_cursor() as cursor:
        cursor.execute(
            '''SELECT month(expense_date) as expense_month, 
               monthname(expense_date) as month_name,
               sum(amount) as total FROM expenses
               GROUP BY expense_month, month_name;
            '''
        )
        data = cursor.fetchall()
        return data       
        

if __name__ == "__main__":
    print(fetch_data_summary("2024-08-02","2024-08-07"))
    print("execution complete")
    
    
