import os
import re
from sqlalchemy import create_engine, text
from airflow.providers.postgres.hooks.postgres import PostgresHook




# 📁 Folder z plikami SQL
BASE_DIR = os.path.dirname(__file__)
SCHEMA_DIR = os.path.join(BASE_DIR)
sql_files = sorted(f for f in os.listdir(SCHEMA_DIR) if f.endswith('.sql'))

# 🔍 Regex do wyciągnięcia nazwy tabeli z CREATE TABLE
table_name_pattern = re.compile(r'CREATE\s+TABLE\s+(IF\s+NOT\s+EXISTS\s+)?("?)(\w+)\2', re.IGNORECASE)

class TableCreator:
    def __init__(self, conn_id: str = "target_postgres"):
        """
        Ładowanie definicji tabel do Postgresa na podstawie plików .sql.
        conn_id -> ID połączenia zdefiniowanego w Airflow Connections.
        """
        hook = PostgresHook(postgres_conn_id=conn_id)
        self.engine = hook.get_sqlalchemy_engine()
        print(f"🔗 Connected to Postgres using conn_id={conn_id}")

    def create_tables(self):
        print(f"📂 Loading SQL files from: {SCHEMA_DIR}\n")
        with self.engine.begin() as connection:
            for filename in sql_files:
                filepath = os.path.join(SCHEMA_DIR, filename)
                with open(filepath, 'r', encoding='utf-8') as file:
                    sql_content = file.read()

                    # 🔎 Wydobądź nazwę tabeli
                    match = table_name_pattern.search(sql_content)
                    if not match:
                        print(f"⚠️ No table found in {filename} (skipping)")
                        continue

                    table_name = match.group(3)
                    print(f"➡️ Found table: {table_name} in {filename}")

                    # 🧪 Sprawdź, czy tabela istnieje
                    check_query = text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM information_schema.tables
                            WHERE table_schema = 'public' AND table_name = :table_name
                        )
                    """)
                    result = connection.execute(check_query, {"table_name": table_name})
                    exists = result.scalar()

                    if exists:
                        print(f"⏩ Table '{table_name}' already exists — skipping {filename}\n")
                        continue

                    # ✅ Wykonaj plik SQL
                    print(f"➡️ Executing {filename}...\n--- SQL BEGIN ---\n{sql_content}\n--- SQL END ---\n")
                    try:
                        connection.execute(text(sql_content))
                        print(f"✅ Done: {filename}\n")
                    except Exception as e:
                        print(f"❌ Error in {filename}: {e}\n")

        print("🏁 Wszystkie skrypty zostały wykonane.")

def main():
    TableCreator().create_tables()