"""Tests: validation unit tests always run. PostgreSQL integration tests run
when a database is reachable (see .env.example) and are skipped otherwise."""
import unittest, core

def pg_available():
    try:
        con = core.connect(); con.close(); return True
    except Exception:
        return False

class TestValidation(unittest.TestCase):
    def test_01_valid_input_passes(self):
        core.validate_complaint("Classroom", "Broken projector", "Room 204", "Projector shows no display.", "High")
    def test_02_empty_title_rejected(self):  # negative
        with self.assertRaises(ValueError):
            core.validate_complaint("Classroom", "", "Room 204", "Valid description here.", "High")
    def test_03_short_description_rejected(self):  # negative
        with self.assertRaises(ValueError):
            core.validate_complaint("Classroom", "Title", "Room 204", "short", "High")
    def test_04_invalid_category_rejected(self):  # negative
        with self.assertRaises(ValueError):
            core.validate_complaint("Cafeteria", "Title", "Room 204", "Valid description here.", "High")
    def test_05_invalid_priority_rejected(self):  # negative
        with self.assertRaises(ValueError):
            core.validate_complaint("Classroom", "Title", "Room 204", "Valid description here.", "Critical")

@unittest.skipUnless(pg_available(), "PostgreSQL not reachable; set .env and start PostgreSQL")
class TestPostgreSQLIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = core.init_db()
        cur = cls.con.cursor()
        cur.execute("TRUNCATE status_updates, complaints, categories, users RESTART IDENTITY CASCADE")
        cls.con.commit(); core.init_db(cls.con)
    @classmethod
    def tearDownClass(cls): cls.con.close()
    def test_06_student_login(self):
        self.assertEqual(core.login(self.con, "student@campus.edu", "student123")["role"], "Student")
    def test_07_admin_login(self):
        self.assertEqual(core.login(self.con, "admin@campus.edu", "admin123")["role"], "Administrator")
    def test_08_wrong_password_rejected(self):  # negative
        self.assertIsNone(core.login(self.con, "student@campus.edu", "wrong"))
    def test_09_submit_complaint(self):
        cid = core.submit_complaint(self.con, 1, "Classroom", "Broken projector", "Room 204", "Projector shows no display.", "High")
        row = [c for c in core.list_complaints(self.con) if c["id"] == cid][0]
        self.assertEqual(row["status"], "Pending")
    def test_10_admin_updates_status(self):
        core.update_status(self.con, 1, 2, "Resolved", "Fixed.")
        self.assertEqual([c for c in core.list_complaints(self.con) if c["id"] == 1][0]["status"], "Resolved")
    def test_11_invalid_status_rejected(self):  # negative
        with self.assertRaises(ValueError): core.update_status(self.con, 1, 2, "Closed")
    def test_12_filter_and_search(self):
        self.assertTrue(all(r["status"] == "Pending" for r in core.list_complaints(self.con, status="Pending")))
        self.assertEqual(len(core.list_complaints(self.con, search="Wi-Fi")), 1)
    def test_13_summary_and_report(self):
        s = core.summary(self.con)
        self.assertEqual(sum(s["by_status"].values()), s["total"])
        self.assertIn("Total complaints:", core.report_text(self.con))
        self.assertIn("Campus Complaint Summary", core.report_html(self.con))
    def test_14_table_limit_and_student_scope(self):
        cur = self.con.cursor()
        cur.execute("SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema='public'")
        self.assertLessEqual(cur.fetchone()["n"], 5)
        self.assertTrue(all(r["student_id"] == 1 for r in core.list_complaints(self.con, student_id=1)))

if __name__ == "__main__":
    unittest.main(verbosity=2)
