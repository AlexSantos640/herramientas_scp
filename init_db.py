
import sqlite3, os
BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, 'inventory.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    with open(os.path.join(BASE_DIR, 'schema.sql'), 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    cur = conn.cursor()
    cur.executemany('INSERT INTO employees (name, role) VALUES (?, ?)', [
        ('Juan Perez', 'Albañil'),
        ('María López', 'Pintora'),
        ('Carlos Martínez', 'Electricista')
    ])
    cur.executemany('INSERT INTO tools (name, stock) VALUES (?, ?)', [
        ('Martillo', 10),
        ('Taladro', 4),
        ('Cinta métrica', 20),
        ('Casco de seguridad', 15)
    ])
    conn.commit()
    conn.close()
    print('Base de datos creada en', DB_PATH)

if __name__ == '__main__':
    init_db()
