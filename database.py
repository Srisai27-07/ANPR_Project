import sqlite3

DB_PATH = 'database/plates.db'

def get_random_plate():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM plates ORDER BY RANDOM() LIMIT 1')
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def get_plate_info_by_filename(filename):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM plates WHERE image_filename = ?', (filename,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def get_plate_info_by_number(plate_number):
    """
    Fetch plate info by performing a robust text match.
    Matches exact alphanumeric string.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # We store clean alphanumeric plate numbers in the DB for easy matching
    c.execute('SELECT * FROM plates WHERE REPLACE(REPLACE(plate_number, " ", ""), "-", "") = ?', (plate_number,))
    row = c.fetchone()
    conn.close()
    
    return dict(row) if row else None
