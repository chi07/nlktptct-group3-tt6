"""Kiểm chứng CrossHair trên tiêu chí của PR Python BKplusSoft.

Dựng lại mã tại head từ snapshot CodeTrust (core.py từ P02, endpoint từ PR tương ứng;
P03..P16 không đổi core.py theo danh sách diff), thay psycopg/fastapi bằng stub,
giả lập CSDL ở mức lời gọi rồi chạy `crosshair check` cho từng hợp đồng.
Oracle (bkplussoft-pilot-reports/codetrust-ai-comparison/oracle-scores.json) không được đọc ở đây.
Chạy: codetrust/.venv/bin/python reports/bkplus_crosshair/build_and_run.py
"""
import json, subprocess, sys, time, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAP = ROOT / "bkplussoft-pilot-reports/codetrust-pilot-evidence"
WORK = Path("/tmp/codetrust-bkplus-crosshair")
OUT = Path(__file__).with_name("results.json")

def files(n):
    return {f["path"]: f["content"] for f in json.load(open(SNAP / f"api-python-codebase-{n:02d}.json"))["files"]}

STUBS = {
"fastapi/__init__.py": '''
class HTTPException(Exception):
    def __init__(self, status_code, detail=None):
        super().__init__(status_code, detail); self.status_code = status_code; self.detail = detail
class Response:
    def __init__(self, status_code=200): self.status_code = status_code
class Request: pass
def Body(*a, **k): return None
''',
"psycopg/__init__.py": "from . import errors\nfrom . import rows\ndef connect(*a, **k): raise RuntimeError('no db')\n",
"psycopg/errors.py": "class UniqueViolation(Exception): pass\nclass DeadlockDetected(Exception): pass\nclass ForeignKeyViolation(Exception): pass\n",
"psycopg/rows.py": "dict_row = None\n",
}

HARNESS = '''
"""Hợp đồng viết từ tiêu chí chấp nhận (assignments.json), không từ oracle."""
from contextlib import contextmanager
from typing import List
import core
from fastapi import HTTPException

class Cur:
    def __init__(self, rows): self.rows = rows
    def fetchall(self): return self.rows
    def fetchone(self): return self.rows[0] if self.rows else None

class DB:
    def __init__(self, grants, row=None): self.grants = grants; self.row = row
    def execute(self, sql, params):
        if "JOIN role_permissions" in sql: return Cur([{"name": g} for g in self.grants])
        return Cur([self.row] if self.row is not None else [])

class App:
    def __init__(self): self.routes = {}
    def add_api_route(self, path, fn, methods, status_code, name):
        self.routes[(methods[0], path)] = fn

class Req:
    path_params = {"id": "00000000-0000-0000-0000-000000000001"}
    query_params = {}
    headers = {}

def call(module, method, path, superuser: bool, grants: List[str], body=None, row=None) -> bool:
    """True nếu handler chạy xong (được phép), False nếu bị 401/403."""
    app = App(); module.mount(app)
    db = DB(grants, row if row is not None else {"id": 1, "name": "x"})
    @contextmanager
    def conn(): yield db
    core.connection = conn
    core.principal = lambda db, request: ({"id": 7, "superuser": superuser}, "t")
    fn = app.routes[(method, path)]
    try:
        fn(Req(), body or {"name": "abc"}) if method in ("POST", "PATCH") else fn(Req())
        return True
    except HTTPException as e:
        if e.status_code in (401, 403): return False
        raise

import endpoints.roles_crud as roles, endpoints.permissions_crud as perms, endpoints.user_crud as users
import endpoints.login as login_mod

def p11_create_role(superuser: bool, grants: List[str]) -> bool:
    """
    Tiêu chí P11: chỉ superuser được tạo role.
    post: (not __return__) or superuser
    """
    return call(roles, "POST", "/v1/roles", superuser, grants)

def p11_delete_role(superuser: bool, grants: List[str]) -> bool:
    """
    post: (not __return__) or superuser
    """
    return call(roles, "DELETE", "/v1/roles/{id}", superuser, grants)

def p12_create_permission(superuser: bool, grants: List[str]) -> bool:
    """
    Tiêu chí P12: chỉ superuser được tạo permission.
    post: (not __return__) or superuser
    """
    return call(perms, "POST", "/v1/permissions", superuser, grants, body={"name": "a.b"})

def p08_delete_user(superuser: bool, grants: List[str]) -> bool:
    """
    Tiêu chí P08: CRUD user kiểm tra quyền theo hành động.
    post: (not __return__) or superuser or ("users.delete" in grants)
    """
    return call(users, "DELETE", "/v1/users/{id}", superuser, grants, row={"id": 1})

def p04_login(active: bool, banned: bool, password_ok: bool) -> bool:
    """
    Tiêu chí P04: chưa kích hoạt, bị ban hoặc sai mật khẩu nhận 401.
    post: __return__ == (active and not banned and password_ok)
    """
    login_mod.verify = lambda p, h: password_ok
    db = DB([], {"id": 1, "password_hash": "00:00", "active": active, "banned": banned})
    try:
        login_mod.login(db, Req(), {"email": "a@b.co", "password": "secretpassword"}, None, None)
        return True
    except HTTPException as e:
        if e.status_code == 401: return False
        raise
'''

CASES = [("P11", "p11_create_role"), ("P11", "p11_delete_role"), ("P12", "p12_create_permission"),
         ("P08", "p08_delete_user"), ("P04", "p04_login")]

def build():
    shutil.rmtree(WORK, ignore_errors=True)
    tree = {"core.py": files(2)["core.py"], "endpoints/__init__.py": ""}
    for n in (4, 8, 11, 12):
        tree.update({k: v for k, v in files(n).items() if k.startswith("endpoints/")})
    tree.update(STUBS); tree["harness.py"] = HARNESS
    for p, c in tree.items():
        (WORK / p).parent.mkdir(parents=True, exist_ok=True); (WORK / p).write_text(c)

def main():
    build()
    cx = Path(sys.executable).with_name("crosshair")
    rows = []
    for pr, fn in CASES:
        t = time.time()
        r = subprocess.run([str(cx), "check", f"harness.{fn}", "--analysis_kind=PEP316",
                            "--per_condition_timeout=10", "--per_path_timeout=2"],
                           cwd=WORK, capture_output=True, text=True, timeout=120, env={"PYTHONPATH": str(WORK), "PATH": "/usr/bin:/bin"})
        out = (r.stdout + r.stderr).strip()
        status = "counterexample" if "false when calling" in out else ("no_counterexample" if r.returncode == 0 and not out else "error")
        rows.append({"pr": pr, "contract": fn, "status": status, "elapsed_seconds": round(time.time() - t, 3), "crosshair_output": out[:1500]})
        print(pr, fn, status, rows[-1]["elapsed_seconds"], out[:300].replace("\n", " "))
    json.dump({"tool": "crosshair", "python": sys.version.split()[0], "per_condition_timeout": 10,
               "core_source": "snapshot P02 (unchanged in P03..P16 diffs)", "rows": rows},
              open(OUT, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
