import mysql.connector
import config

print("Step 1: Python file started")

try:
    print("Step 2: Connecting to MySQL...")

    conn = mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        use_pure=True
    )

    print("Step 3: MySQL connected successfully")

    cursor = conn.cursor()

    with open("schema.sql", "r", encoding="utf-8") as file:
        sql_code = file.read()

    statements = sql_code.split(";")

    for statement in statements:
        if statement.strip():
            cursor.execute(statement)

    conn.commit()
    cursor.close()
    conn.close()

    print("Step 4: Database and tables created successfully!")

except Exception as e:
    print("ERROR:", e)
