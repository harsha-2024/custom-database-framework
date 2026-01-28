from pathlib import Path
from novadb.sql import parse
from novadb.engine import Engine

if __name__=='__main__':
    eng=Engine(Path('./data'))
    for stmt in [
        "CREATE TABLE users (id INT, name TEXT)",
        "INSERT INTO users VALUES (1, 'Ada')",
        "INSERT INTO users VALUES (2, 'Linus')",
        "SELECT * FROM users WHERE id = 2"
    ]:
        res=eng.execute(parse(stmt))
        print(list(res) if res else res)
