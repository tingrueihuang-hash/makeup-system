"""補習班預約補課系統 v3 測試程式（不修改原程式，只從外部呼叫）

用法：在本檔所在資料夾執行
    python test_v3.py ..

每個測試都會把程式複製到暫存資料夾、寫入一份虛構的範例資料，
並把「今天」固定為 2026-12-02（星期三），因此結果可以重現，也不會改到原本的資料。
"""
import builtins, contextlib, csv, importlib, io, os, shutil, sys, tempfile, unittest
from datetime import date

PROGRAM_DIR = os.path.abspath(sys.argv.pop(1) if len(sys.argv) > 1 else "..")
TODAY = date(2026, 12, 2)  # 星期三


class FakeDate(date):
    @classmethod
    def today(cls):
        return TODAY


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def make_demo_data(data_dir):
    """虛構的範例資料。"""
    os.makedirs(data_dir, exist_ok=True)
    write_csv(f"{data_dir}/users.csv", ["user_id", "password", "role"],
              [["A001", "a123", "admin"], ["T001", "t123", "teacher"], ["T002", "t123", "teacher"]])
    write_csv(f"{data_dir}/students.csv", ["student_id", "name", "class_name"],
              [["S001", "陳小明", "國二A班"], ["S002", "林小華", "國二A班"], ["S003", "張小美", "國二A班"],
               ["S004", "李小安", "國三A班"]] + [[f"S{i:03d}", n, "國二A班"] for i, n in zip(range(5, 16),
              ["王小婷", "黃小宇", "吳小涵", "劉小晴", "蔡小翔", "楊小芸", "許小傑", "鄭小萱", "謝小豪", "郭小妤", "周小凱"])])
    write_csv(f"{data_dir}/courses.csv", ["course_id", "subject", "class_name", "teacher_id", "weekday", "start_time"],
              [["C1", "數學", "國二A班", "T001", "星期一", "19:00"], ["C2", "英文", "國二A班", "T002", "星期三", "19:00"],
               ["C3", "理化", "國二A班", "T001", "星期六", "10:00"], ["C4", "數學", "國三A班", "T001", "星期五", "19:00"]])
    write_csv(f"{data_dir}/lessons.csv", ["lesson_id", "course_id", "lesson_date", "content", "video_name",
                                          "worksheet", "exam", "homework", "next_exam"],
              [["001", "C1", "2026-11-23", "第三章 3-1～3-2 一元二次方程式", "國二數學_3-1_1123", "講義 3-1",
                "3-1 小考", "講義 p.20～25", "3-2"],
               ["002", "C3", "2026-11-28", "第四章 4-1 功與能", "國二理化_4-1_1128", "練習卷 4-1", "無", "無", "4-1"]])
    absences = [["001", "S003", "C1", "2026-11-23", "001", "生病", "pending"],
                ["002", "S003", "C2", "2026-11-25", "", "學校活動", "pending"]]
    bookings = []
    # 12/5（六）14:00 已有 10 人預約，用來測試額滿
    for k, i in enumerate(range(5, 15), start=3):
        absences.append([f"{k:03d}", f"S{i:03d}", "C3", "2026-11-28", "002", "家庭因素", "booked"])
        bookings.append([f"{k - 2:03d}", f"S{i:03d}", f"{k:03d}", "2026-12-05", "14:00", "booked"])
    write_csv(f"{data_dir}/absences.csv", ["absence_id", "student_id", "course_id", "lesson_date", "lesson_id",
                                           "reason", "status"], absences)
    write_csv(f"{data_dir}/bookings.csv", ["booking_id", "student_id", "absence_id", "makeup_date",
                                           "makeup_time", "status"], bookings)


class Program:
    """把程式複製到暫存資料夾並載入模組。"""
    def __init__(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "app")
        shutil.copytree(PROGRAM_DIR, self.dir, ignore=shutil.ignore_patterns("data", "__pycache__", "*.docx", "*.txt"))
        make_demo_data(os.path.join(self.dir, "data"))
        for name in ["data_manager", "login", "booking", "administration", "teacher", "main"]:
            sys.modules.pop(name, None)
        sys.path.insert(0, self.dir)
        self.dm = importlib.import_module("data_manager")
        self.login = importlib.import_module("login")
        self.booking = importlib.import_module("booking")
        self.admin = importlib.import_module("administration")
        self.teacher = importlib.import_module("teacher")
        for m in (self.booking, self.admin, self.teacher):
            m.date = FakeDate
        sys.path.remove(self.dir)

    def run(self, func, answers, *args):
        """以預先準備的輸入執行互動式函式，回傳畫面輸出。"""
        it = iter(answers)
        out = io.StringIO()
        old_input = builtins.input
        builtins.input = lambda prompt="": (out.write(prompt), next(it))[1]
        try:
            with contextlib.redirect_stdout(out):
                try:
                    func(*args)
                except StopIteration:
                    pass
        finally:
            builtins.input = old_input
        return out.getvalue()

    def rows(self, name):
        return self.dm.read_data(name)

    def absence(self, aid):
        return self.dm.get_record("absences.csv", "absence_id", aid)

    def close(self):
        shutil.rmtree(self.tmp)


class V3Test(unittest.TestCase):
    def setUp(self):
        self.p = Program()

    def tearDown(self):
        self.p.close()

    def quiet(self, func, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            result = func(*args)
        return result, out.getvalue()

    # T01 登入驗證
    def test_t01_login(self):
        a = self.p.login.authenticate
        self.assertEqual(a("A001", "a123")["role"], "admin")
        self.assertEqual(a("T001", "t123")["role"], "teacher")
        self.assertIsNone(a("A001", "wrong"))
        self.assertIsNone(a("X999", "a123"))

    # T02 請假日期與課程星期不符（例外）
    def test_t02_absence_weekday_mismatch(self):
        course = self.p.dm.get_record("courses.csv", "course_id", "C1")  # 星期一
        ok, out = self.quiet(self.p.admin.validate_lesson_date, course, "2026-12-02")
        self.assertFalse(ok); self.assertIn("請假日期與課程星期不符合", out)
        ok, _ = self.quiet(self.p.admin.validate_lesson_date, course, "2026-12-07")
        self.assertTrue(ok)

    # T03 請假登記成功，且自動連結已登記的授課紀錄；同一堂課重複請假被拒絕
    def test_t03_register_absence(self):
        # 選學生 1（陳小明）→ 課程 1（數學 C1）→ 日期 → 原因
        out = self.p.run(self.p.admin.register_absence, ["1", "1", "2026-11-23", "生病"])
        self.assertIn("學生請假登記成功", out); self.assertIn("已連結教師授課紀錄", out)
        new = [r for r in self.p.rows("absences.csv") if r["student_id"] == "S001"][0]
        self.assertEqual((new["status"], new["lesson_id"]), ("pending", "001"))
        out = self.p.run(self.p.admin.register_absence, ["1", "1", "2026-11-23", "生病"])
        self.assertIn("已經有請假紀錄", out)

    # T04 教師尚未登記授課內容時不能預約（例外）
    def test_t04_require_lesson_record(self):
        ok, out = self.quiet(self.p.booking.create_booking, self.p.absence("002"), "2026-12-07", "18:00")
        self.assertFalse(ok); self.assertIn("教師尚未登記", out)

    # T05 補課日期不可早於或等於請假日期、不可超過兩個月、不可早於今天（例外）
    def test_t05_date_rules(self):
        ab = self.p.absence("001")  # 請假日 2026-11-23
        ok, out = self.quiet(self.p.booking.create_booking, ab, "2026-12-01", "18:00")
        self.assertFalse(ok); self.assertIn("兩個月內", out)          # 昨天
        ok, out = self.quiet(self.p.booking.create_booking, ab, "2027-03-01", "18:00")
        self.assertFalse(ok); self.assertIn("兩個月內", out)          # 超過兩個月
        ab2 = dict(ab, lesson_date="2026-12-07")
        rows = self.p.rows("absences.csv")
        for r in rows:
            if r["absence_id"] == "001":
                r["lesson_date"] = "2026-12-07"
        self.p.dm.write_data("absences.csv", rows)
        ok, out = self.quiet(self.p.booking.create_booking, ab2, "2026-12-07", "18:00")
        self.assertFalse(ok); self.assertIn("必須晚於請假日期", out)  # 同一天

    # T06 平日選擇不存在的時段（例外）
    def test_t06_invalid_slot(self):
        ok, out = self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-03", "09:00")
        self.assertFalse(ok); self.assertIn("沒有這個補課時段", out)

    # T07 時段額滿時拒絕預約，畫面上也不能選（例外）
    def test_t07_full_slot(self):
        self.assertEqual(self.p.booking.get_remaining_capacity("2026-12-05", "14:00"), 0)
        ok, out = self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-05", "14:00")
        self.assertFalse(ok); self.assertIn("額滿", out)
        out = self.p.run(self.p.booking.choose_makeup_time, ["14:00"], "2026-12-05")
        self.assertIn("時段錯誤或名額已滿", out)

    # T08 完整預約流程成功：寫入預約、請假狀態改為已預約
    def test_t08_book_success(self):
        # 選第 1 筆待預約（張小美 數學）→ 日期清單選第 1 個（今天 12/2，當天可預約）→ 18:00 → 確認
        out = self.p.run(self.p.booking.book_makeup, ["1", "1", "18:00", "Y"])
        self.assertIn("補課預約成功", out); self.assertIn("第三章 3-1～3-2", out)
        self.assertEqual(self.p.absence("001")["status"], "booked")
        b = [r for r in self.p.rows("bookings.csv") if r["absence_id"] == "001"][0]
        self.assertEqual((b["makeup_date"], b["makeup_time"], b["status"]), ("2026-12-02", "18:00", "booked"))

    # T09 同一筆請假不能重複預約（例外）
    def test_t09_double_booking(self):
        self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-03", "18:00")
        ok, out = self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-04", "18:00")
        self.assertFalse(ok); self.assertIn("不能重複預約", out)

    # T10 取消預約：釋出名額、請假恢復為待預約
    def test_t10_cancel_booking(self):
        out = self.p.run(self.p.booking.cancel_booking, ["1", "Y"])  # 取消 12/5 14:00 第一筆
        self.assertIn("名額已釋出", out)
        self.assertEqual(self.p.booking.get_remaining_capacity("2026-12-05", "14:00"), 1)
        self.assertEqual(self.p.absence("003")["status"], "pending")

    # T11 補課點名：未到補課日不能點名；到場後請假改為已完成
    def test_t11_attendance(self):
        self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-03", "18:00")
        out = self.p.run(self.p.admin.mark_attendance, ["1"])  # 清單第一筆是 12/3
        self.assertIn("尚未到補課日期", out)
        self.p.admin.date = type("D", (date,), {"today": classmethod(lambda c: date(2026, 12, 3))})
        out = self.p.run(self.p.admin.mark_attendance, ["1", "1"])
        self.assertIn("點名完成", out)
        self.assertEqual(self.p.absence("001")["status"], "completed")

    # T12 標記未到：預約改為未到並釋出名額，請假恢復為待預約，可重新預約
    def test_t12_no_show(self):
        self.p.admin.date = type("D", (date,), {"today": classmethod(lambda c: date(2026, 12, 5))})
        out = self.p.run(self.p.admin.mark_attendance, ["1", "2", "Y"])
        self.assertIn("已標記為未到", out)
        self.assertEqual(self.p.booking.get_remaining_capacity("2026-12-05", "14:00"), 1)
        self.assertEqual(self.p.absence("003")["status"], "pending")
        ok, _ = self.quiet(self.p.booking.create_booking, self.p.absence("003"), "2026-12-06", "09:00")
        self.assertTrue(ok)

    # T13 取消請假：已預約的補課一併取消並釋出名額
    def test_t13_cancel_absence(self):
        # 可取消清單：001、002（待預約）、003…（已預約）；第 3 筆是 003
        out = self.p.run(self.p.admin.cancel_absence, ["3", "Y"])
        self.assertIn("補課預約也已取消", out)
        self.assertEqual(self.p.absence("003")["status"], "cancelled")
        self.assertEqual(self.p.booking.get_remaining_capacity("2026-12-05", "14:00"), 1)

    # T14 教師登記授課內容後，自動連結先前的請假，學生即可預約
    def test_t14_teacher_record_links_absence(self):
        lesson = {"lesson_id": "003", "course_id": "C2", "lesson_date": "2026-11-25", "content": "Unit 5",
                  "video_name": "國二英文_U5_1125", "worksheet": "", "exam": "", "homework": "", "next_exam": ""}
        self.p.dm.add_record("lessons.csv", lesson)
        self.assertEqual(self.p.teacher.link_absences(lesson), 1)
        self.assertEqual(self.p.absence("002")["lesson_id"], "003")
        ok, _ = self.quiet(self.p.booking.create_booking, self.p.absence("002"), "2026-12-07", "18:00")
        self.assertTrue(ok)

    # T15 教師只看得到自己的課程
    def test_t15_teacher_courses(self):
        ids = [c["course_id"] for c in self.p.teacher.get_teacher_courses("T001")]
        self.assertEqual(ids, ["C1", "C3", "C4"])

    # ===== 已知問題：以下測試記錄目前的行為，結果是「系統允許」 =====

    # K01 未依上課日期順序補課：系統目前允許先預約較晚的請假
    def test_k01_order_not_enforced(self):
        lesson = {"lesson_id": "003", "course_id": "C2", "lesson_date": "2026-11-25", "content": "Unit 5"}
        self.p.dm.add_record("lessons.csv", lesson); self.p.teacher.link_absences(lesson)
        ok, _ = self.quiet(self.p.booking.create_booking, self.p.absence("002"), "2026-12-07", "18:00")
        self.assertTrue(ok, "目前未檢查補課順序（已知問題）")

    # K02 同一位學生在同一時段可預約兩堂：系統目前允許
    def test_k02_same_slot_twice(self):
        lesson = {"lesson_id": "003", "course_id": "C2", "lesson_date": "2026-11-25", "content": "Unit 5"}
        self.p.dm.add_record("lessons.csv", lesson); self.p.teacher.link_absences(lesson)
        ok1, _ = self.quiet(self.p.booking.create_booking, self.p.absence("001"), "2026-12-07", "18:00")
        ok2, _ = self.quiet(self.p.booking.create_booking, self.p.absence("002"), "2026-12-07", "18:00")
        self.assertTrue(ok1 and ok2, "目前未檢查同一學生同一時段（已知問題）")


if __name__ == "__main__":
    unittest.main(verbosity=2)
