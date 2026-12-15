"""SQLite enam tabel sesuai ERD: products, reviews, predictions, explanations, models, evaluations."""
import json, sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "emosiulasan.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS reviews(
  id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products(id), text TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'manual', replied INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS models(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, method TEXT, base TEXT, is_proposed INTEGER DEFAULT 0,
  is_active INTEGER DEFAULT 0, note TEXT, trained_at TEXT);
CREATE TABLE IF NOT EXISTS predictions(
  id INTEGER PRIMARY KEY, review_id INTEGER NOT NULL REFERENCES reviews(id), model_id INTEGER REFERENCES models(id),
  emotion TEXT NOT NULL, confidence REAL NOT NULL, probs_json TEXT NOT NULL, sentiment TEXT NOT NULL,
  sentiment_prob REAL NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS explanations(
  id INTEGER PRIMARY KEY, prediction_id INTEGER NOT NULL REFERENCES predictions(id), word TEXT NOT NULL,
  weight REAL NOT NULL, method TEXT DEFAULT 'LIME');
CREATE TABLE IF NOT EXISTS evaluations(
  id INTEGER PRIMARY KEY, model_id INTEGER NOT NULL REFERENCES models(id), split TEXT, n_seeds INTEGER,
  f1_macro REAL, f1_sd REAL, accuracy REAL, acc_sd REAL, f1_sentiment REAL, cm_json TEXT, note TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')));
"""


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def init():
    DB.parent.mkdir(exist_ok=True)
    with conn() as c:
        c.executescript(SCHEMA)
        if c.execute("SELECT COUNT(*) FROM models").fetchone()[0] == 0:
            res = ROOT / "data" / "results.json"
            if res.exists():
                for m in json.load(open(res, encoding="utf8"))["models"]:
                    cur = c.execute("INSERT INTO models(name,method,base,is_proposed,is_active,note,trained_at) VALUES(?,?,?,?,?,?,?)",
                                    (m["name"], m["method"], m.get("base"), int(m.get("proposed", 0)), int(m.get("active", 0)),
                                     m.get("note"), m.get("trained_at")))
                    c.execute("""INSERT INTO evaluations(model_id,split,n_seeds,f1_macro,f1_sd,accuracy,acc_sd,f1_sentiment,cm_json,note)
                                 VALUES(?,?,?,?,?,?,?,?,?,?)""",
                              (cur.lastrowid, "test", m.get("n_seeds"), m.get("f1"), m.get("f1_sd"), m.get("acc"), m.get("acc_sd"),
                               m.get("sent_f1"), json.dumps(m.get("cm")) if m.get("cm") else None, m.get("eval_note")))


def q(sql, params=()):
    with conn() as c:
        return pd.read_sql_query(sql, c, params=params)


def active_model_id():
    with conn() as c:
        r = c.execute("SELECT id FROM models WHERE is_active=1 ORDER BY id LIMIT 1").fetchone()
        return r["id"] if r else None


def get_or_create_product(name):
    name = (name or "").strip()
    if not name:
        return None
    with conn() as c:
        c.execute("INSERT OR IGNORE INTO products(name) VALUES(?)", (name,))
        return c.execute("SELECT id FROM products WHERE name=?", (name,)).fetchone()["id"]


def save_review(text, product_id, source, pe, ps, explanation=None):
    """Simpan satu ulasan beserta prediksinya (dan kata pemicu bila ada). Mengembalikan prediction_id."""
    from .labels import EM
    k = int(pe.argmax())
    with conn() as c:
        rid = c.execute("INSERT INTO reviews(product_id,text,source) VALUES(?,?,?)", (product_id, text, source)).lastrowid
        pid = c.execute("""INSERT INTO predictions(review_id,model_id,emotion,confidence,probs_json,sentiment,sentiment_prob)
                           VALUES(?,?,?,?,?,?,?)""",
                        (rid, active_model_id(), EM[k], float(pe[k]), json.dumps([float(x) for x in pe]),
                         "Positive" if ps[1] >= ps[0] else "Negative", float(max(ps)))).lastrowid
        for w, v in (explanation or []):
            c.execute("INSERT INTO explanations(prediction_id,word,weight) VALUES(?,?,?)", (pid, w, v))
    return pid


def save_explanation(prediction_id, expl):
    with conn() as c:
        c.execute("DELETE FROM explanations WHERE prediction_id=?", (prediction_id,))
        for w, v in expl:
            c.execute("INSERT INTO explanations(prediction_id,word,weight) VALUES(?,?,?)", (prediction_id, w, v))


def products():
    return q("SELECT p.id,p.name,COUNT(r.id) n FROM products p LEFT JOIN reviews r ON r.product_id=p.id GROUP BY p.id ORDER BY p.name")


def preds_for(product_id=None, days=None):
    sql = """SELECT p.id pid, r.id rid, r.text, r.replied, r.created_at, p.emotion, p.confidence, p.sentiment, pr.name product
             FROM predictions p JOIN reviews r ON r.id=p.review_id LEFT JOIN products pr ON pr.id=r.product_id WHERE 1=1"""
    par = []
    if product_id:
        sql += " AND r.product_id=?"; par.append(product_id)
    if days:
        sql += " AND r.created_at >= datetime('now','localtime',?)"; par.append(f"-{days} days")
    return q(sql + " ORDER BY p.confidence DESC", par)


def trigger_words(pids):
    if not len(pids):
        return pd.DataFrame(columns=["word", "n"])
    ph = ",".join("?" * len(pids))
    return q(f"SELECT word, COUNT(DISTINCT prediction_id) n FROM explanations WHERE prediction_id IN ({ph}) GROUP BY word ORDER BY n DESC, word LIMIT 8", list(pids))


def words_of(pid):
    return q("SELECT word, weight FROM explanations WHERE prediction_id=? ORDER BY weight DESC", (pid,))


def mark_replied(rid, val=1):
    with conn() as c:
        c.execute("UPDATE reviews SET replied=? WHERE id=?", (val, rid))


def evaluations():
    return q("""SELECT m.id mid, m.name, m.method, m.is_proposed, m.is_active, e.n_seeds, e.f1_macro, e.f1_sd, e.accuracy, e.acc_sd,
                       e.f1_sentiment, e.cm_json, e.note, e.created_at
                FROM models m LEFT JOIN evaluations e ON e.model_id=m.id ORDER BY m.id""")


def update_evaluation(model_id, f1, acc, sent_f1, cm, n):
    with conn() as c:
        c.execute("""UPDATE evaluations SET f1_macro=?,accuracy=?,f1_sentiment=?,cm_json=?,n_seeds=1,f1_sd=NULL,acc_sd=NULL,
                     note=?,created_at=datetime('now','localtime') WHERE model_id=?""",
                  (f1, acc, sent_f1, json.dumps(cm), f"Dievaluasi ulang pada {n} ulasan uji (seed 0)", model_id))
