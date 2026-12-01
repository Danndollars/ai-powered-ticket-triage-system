import sqlite3

DATABASE_NAME = "support_system.db"

def get_connection():

    conn = sqlite3.connect(DATABASE_NAME)

    return conn


def create_table():

    conn = get_connection() 
    c = conn.cursor()

    c.execute("""
          CREATE TABLE IF NOT EXISTS tickets (
          
          ticket_id TEXT PRIMARY KEY, 

          customer_name TEXT,
          customer_email TEXT, 
          
          subject TEXT,
          description TEXT,

          status TEXT,
          priority TEXT,

          intent TEXT,
          sentiment TEXT,

          department TEXT,

          ai_response TEXT,

          created_at TEXT
          ) 
          """)

    conn.commit()

    conn.close()

    print("database setup complete")

#create_table()

def drop_table():

    conn = get_connection() 

    c = conn.cursor()

    c.execute("DROP TABLE IF EXISTS tickets")

    conn.commit()

    conn.close()

    print("Table dropped successfully")

#drop_table()

#create_table()