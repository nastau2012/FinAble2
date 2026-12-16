import sqlite3
from datetime import date

class Database:
    def __init__(self,path):
        self.path=path
        self.init_db()
    def connect(self):
        con=sqlite3.connect(self.path)
        con.row_factory=sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        return con
    def init_db(self):
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT UNIQUE NOT NULL,
              password_hash TEXT NOT NULL, currency TEXT DEFAULT 'BYN');
            CREATE TABLE IF NOT EXISTS categories(
              id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
              name TEXT NOT NULL, kind TEXT NOT NULL, limit_amount REAL,
              UNIQUE(user_id,name,kind), FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS transactions(
              id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
              amount REAL NOT NULL, date TEXT NOT NULL, category TEXT NOT NULL,
              kind TEXT NOT NULL, comment TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS budgets(
              id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
              period TEXT NOT NULL, limit_amount REAL NOT NULL,
              UNIQUE(user_id,period), FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
            """)
    def user_by_login(self,login):
        with self.connect() as c: return c.execute("SELECT * FROM users WHERE login=?",(login,)).fetchone()
    def create_user(self,login,pwd_hash):
        with self.connect() as c:
            cur=c.execute("INSERT INTO users(login,password_hash) VALUES(?,?)",(login,pwd_hash))
            uid=cur.lastrowid
            defaults=[("Зарплата","income",None),("Подарки","income",None),("Продукты","expense",None),
                      ("Транспорт","expense",None),("Жильё","expense",None),("Развлечения","expense",None)]
            c.executemany("INSERT INTO categories(user_id,name,kind,limit_amount) VALUES(?,?,?,?)",
                          [(uid,*x) for x in defaults])
    def add_transaction(self,uid,amount,day,category,kind,comment):
        with self.connect() as c:
            c.execute("INSERT INTO transactions(user_id,amount,date,category,kind,comment) VALUES(?,?,?,?,?,?)",
                      (uid,amount,day,category,kind,comment))
    def transactions(self,uid,limit=None):
        sql="SELECT * FROM transactions WHERE user_id=? ORDER BY date DESC,id DESC"
        args=[uid]
        if limit: sql+=" LIMIT ?"; args.append(limit)
        with self.connect() as c: return c.execute(sql,args).fetchall()
    def delete_transaction(self,tid,uid):
        with self.connect() as c: c.execute("DELETE FROM transactions WHERE id=? AND user_id=?",(tid,uid))
    def categories(self,uid):
        with self.connect() as c: return c.execute("SELECT * FROM categories WHERE user_id=? ORDER BY kind,name",(uid,)).fetchall()
    def category_names(self,uid,kind):
        with self.connect() as c:
            rows=c.execute("SELECT name FROM categories WHERE user_id=? AND kind=? ORDER BY name",(uid,kind)).fetchall()
            return [r["name"] for r in rows]
    def add_category(self,uid,name,kind,limit_amount=None):
        with self.connect() as c:
            c.execute("INSERT OR IGNORE INTO categories(user_id,name,kind,limit_amount) VALUES(?,?,?,?)",
                      (uid,name,kind,limit_amount))
    def set_budget(self,uid,period,amount):
        with self.connect() as c:
            c.execute("INSERT INTO budgets(user_id,period,limit_amount) VALUES(?,?,?) "
                      "ON CONFLICT(user_id,period) DO UPDATE SET limit_amount=excluded.limit_amount",
                      (uid,period,amount))
    def budget(self,uid,period):
        with self.connect() as c: return c.execute("SELECT * FROM budgets WHERE user_id=? AND period=?",(uid,period)).fetchone()
    def month_expenses(self,uid,month):
        with self.connect() as c:
            row=c.execute("SELECT COALESCE(SUM(amount),0) total FROM transactions WHERE user_id=? AND kind='expense' AND substr(date,1,7)=?",
                          (uid,month)).fetchone()
            return float(row["total"])
    def summary(self,uid,month=None):
        where="user_id=?"; args=[uid]
        if month: where+=" AND substr(date,1,7)=?"; args.append(month)
        with self.connect() as c:
            rows=c.execute(f"SELECT kind,COALESCE(SUM(amount),0) total FROM transactions WHERE {where} GROUP BY kind",args).fetchall()
        values={"income":0.0,"expense":0.0}
        for r in rows: values[r["kind"]]=float(r["total"])
        values["balance"]=values["income"]-values["expense"]
        return values
    def expenses_by_category(self,uid,month):
        with self.connect() as c:
            rows=c.execute("SELECT category,SUM(amount) amount FROM transactions WHERE user_id=? AND kind='expense' AND substr(date,1,7)=? GROUP BY category ORDER BY amount DESC",
                           (uid,month)).fetchall()
            return [(r["category"],float(r["amount"])) for r in rows]
