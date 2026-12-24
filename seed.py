"""Create tables and insert sample data into PostgreSQL."""
import core
if __name__ == "__main__":
    core.init_db().close()
    print("Schema created and sample data seeded.")
