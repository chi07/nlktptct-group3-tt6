import unittest

from vendor_signatures import check


class SignatureTests(unittest.TestCase):
    versions = {"fastapi": "0.115.0", "psycopg": "3.2.1"}

    def test_valid_calls(self):
        code = """from fastapi import FastAPI, Depends, Query, Header, Body, HTTPException
import psycopg as pg
from psycopg import conninfo, sql
FastAPI(title="Example")
Depends(use_cache=False)
Query(1, ge=0)
Header(None)
Body()
HTTPException(status_code=404)
pg.connect("dbname=test", autocommit=True)
pg.Connection.connect()
conninfo.make_conninfo(user="test")
conninfo.conninfo_to_dict("")
sql.SQL("SELECT 1")
sql.Placeholder()
"""
        result = check("app.py", code, self.versions)
        self.assertEqual(result["violations"], [])
        self.assertEqual(result["checked_calls"], 12)

    def test_invalid_calls(self):
        code = """from fastapi import FastAPI, Depends, HTTPException
import psycopg as pg
from psycopg import sql
FastAPI("Example")
Depends(cache=True)
HTTPException()
pg.connect("a", "b")
sql.SQL()
sql.Placeholder(unknown=True)
"""
        result = check("app.py", code, self.versions)
        self.assertEqual([v["line"] for v in result["violations"]], list(range(4, 10)))

    def test_missing_version(self):
        with self.assertRaises(ValueError):
            check("app.py", "pass", {})

    def test_dynamic_arguments(self):
        result = check("app.py", "from fastapi import HTTPException\nHTTPException(**kwargs)", self.versions)
        self.assertFalse(result["violations"])
