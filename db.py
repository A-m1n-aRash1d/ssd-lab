
import sqlite3

def init_db(path, hasher):
    con = sqlite3.connect(path)

    con.executescript("""
    DROP TABLE IF EXISTS users;
    DROP TABLE IF EXISTS results;
    DROP TABLE IF EXISTS fines;

    CREATE TABLE users(
        id INTEGER PRIMARY KEY,
        username TEXT,
        password TEXT,
        role TEXT
    );

    CREATE TABLE results(
        id INTEGER PRIMARY KEY,
        owner_id INTEGER,
        subject TEXT,
        marks INTEGER
    );

    CREATE TABLE fines(
        id INTEGER PRIMARY KEY,
        owner_id INTEGER,
        amount INTEGER,
        status TEXT
    );
    """)

    users = [
        (1, "ali", "ali123", "student"),
        (2, "sara", "sara123", "student"),
        (3, "admin", "admin123", "admin"),
        (4, "librarian", "lib123", "librarian")
    ]

    for uid, name, pw, role in users:
        con.execute(
            "INSERT INTO users VALUES(?,?,?,?)",
            (uid, name, hasher(pw), role)
        )

    con.execute(
        "INSERT INTO results VALUES(1,1,'Secure Software Design',71)"
    )
    con.execute(
        "INSERT INTO results VALUES(2,2,'Secure Software Design',88)"
    )

    con.execute(
        "INSERT INTO fines VALUES(1,1,500,'Unpaid')"
    )
    con.execute(
        "INSERT INTO fines VALUES(2,2,300,'Paid')"
    )

    con.commit()
    con.close()