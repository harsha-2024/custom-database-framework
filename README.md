# NovaDB (mini)

A compact, educational **database framework** in Python 3.10+. Includes:
- pluggable storage (LSM-like memtable + SSTable files) with WAL
- tiny SQL executor (CREATE TABLE, INSERT, SELECT, DELETE)
- demo HTTP server

## Quick start
```bash
python -m novadb.sql <<'SQL'
CREATE TABLE users (id INT, name TEXT);
INSERT INTO users VALUES (1, 'Ada');
SELECT * FROM users WHERE id = 1;
SQL
```
