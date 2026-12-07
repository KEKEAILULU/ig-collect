# 用途: GitHub Actions 定时采集 Instagram 公开数据 -> data/ig.db
import os, sqlite3, time, pathlib
import instaloader

DATA = pathlib.Path("data"); DATA.mkdir(exist_ok=True)
DB = DATA / "ig.db"
USER = os.environ.get("IG_USERNAME", "")

TARGETS = []
tp = pathlib.Path("targets.txt")
if tp.exists():
    TARGETS = [l.strip() for l in tp.read_text(encoding="utf-8").splitlines()
               if l.strip() and not l.strip().startswith("#")]

L = instaloader.Instaloader()
if USER:
    L.load_session_from_file(USER)   # session 由 workflow 从 secrets 还原

con = sqlite3.connect(DB)
con.execute("""CREATE TABLE IF NOT EXISTS profiles(
  username TEXT, followers INTEGER, following INTEGER, posts INTEGER,
  full_name TEXT, bio TEXT, snapshot_at TEXT, PRIMARY KEY(username, snapshot_at))""")
con.execute("""CREATE TABLE IF NOT EXISTS posts(
  shortcode TEXT PRIMARY KEY, username TEXT, likes INTEGER, comments INTEGER,
  views INTEGER, is_video INTEGER, taken_at TEXT)""")

for u in TARGETS:
    try:
        p = instaloader.Profile.from_username(L.context, u)
        con.execute("INSERT OR REPLACE INTO profiles VALUES (?,?,?,?,?,?,datetime('now'))",
                    (p.username, p.followers, p.followees, p.mediacount, p.full_name, p.biography))
        for post in p.get_posts():
            con.execute("INSERT OR REPLACE INTO posts VALUES (?,?,?,?,?,?,?)",
                        (post.shortcode, u, post.like_count, post.comments,
                         post.video_view_count, int(post.is_video), post.date_utc.isoformat()))
            time.sleep(2)              # 限速：每请求 >= 2 秒
        con.commit()
        print("OK", u, flush=True)
    except Exception as e:
        con.commit()
        print("FAIL", u, type(e).__name__, e, flush=True)
        time.sleep(30)                # 出错退避，不硬刷
con.close()
