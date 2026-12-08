
import os
import csv
import shutil
from datetime import datetime


# ==========================================
# 一、資料夾設定
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


# ==========================================
# 二、六個 CSV 檔案的欄位設定
# ==========================================

HEADERS = {
    "users.csv": [
        "user_id",
        "password",
        "role"
    ],

    "students.csv": [
        "student_id",
        "name",
        "class_name"
    ],

    "courses.csv": [
        "course_id",
        "subject",
        "class_name",
        "teacher_id",
        "weekday",
        "start_time"
    ],

    "lessons.csv": [
        "lesson_id",
        "course_id",
        "lesson_date",
        "content",
        "video_name",
        "worksheet",
        "exam",
        "homework",
        "next_exam"
    ],

    "absences.csv": [
        "absence_id",
        "student_id",
        "course_id",
        "lesson_date",
        "lesson_id",
        "reason",
        "status"
    ],

    "bookings.csv": [
        "booking_id",
        "student_id",
        "absence_id",
        "makeup_date",
        "makeup_time",
        "status"
    ]
}


# ==========================================
# 三、取得 CSV 檔案路徑
# ==========================================

def get_file_path(filename):

    if not filename.endswith(".csv"):
        filename += ".csv"

    if filename not in HEADERS:
        raise ValueError(f"不支援的資料檔案：{filename}")

    return os.path.join(DATA_DIR, filename)


# ==========================================
# 四、直接讀取 CSV（內部使用）
# ==========================================

def _read_csv_raw(filename):

    path = os.path.join(DATA_DIR, filename)

    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            return []

        return [
            dict(row)
            for row in reader
        ]


# ==========================================
# 五、建立資料夾及六個 CSV 檔案
# ==========================================

def ensure_data_files():

    os.makedirs(DATA_DIR, exist_ok=True)

    for filename, headers in HEADERS.items():

        path = os.path.join(DATA_DIR, filename)

        if not os.path.exists(path):

            with open(
                path,
                "w",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                writer = csv.writer(file)
                writer.writerow(headers)

    # 檢查及升級舊版請假資料
    migrate_absences()


# ==========================================
# 六、舊版 absences.csv 資料格式遷移
# ==========================================

def migrate_absences():

    filename = "absences.csv"
    path = os.path.join(DATA_DIR, filename)

    if not os.path.exists(path):
        return

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)
        old_headers = reader.fieldnames or []
        old_rows = list(reader)

    new_headers = HEADERS[filename]

    # 已經是新版格式，不需要遷移
    if old_headers == new_headers:
        return

    # 建立遷移前備份
    backup_path = path + ".pre_migration.bak"

    if not os.path.exists(backup_path):
        shutil.copy2(path, backup_path)

    # 讀取課堂資料，用 lesson_id 找回課程及日期
    lesson_rows = _read_csv_raw("lessons.csv")

    lesson_lookup = {}

    for lesson in lesson_rows:

        lesson_id = str(lesson.get("lesson_id", "")).strip()

        if lesson_id:
            lesson_lookup[lesson_id] = lesson

    new_rows = []

    for old_row in old_rows:

        lesson_id = str(
            old_row.get("lesson_id", "")
        ).strip()

        lesson = lesson_lookup.get(lesson_id, {})

        course_id = str(
            old_row.get("course_id", "")
        ).strip()

        lesson_date = str(
            old_row.get("lesson_date", "")
        ).strip()

        # 如果舊資料沒有課程編號及日期，
        # 嘗試從原本的 lesson_id 找回
        if not course_id:
            course_id = str(
                lesson.get("course_id", "")
            ).strip()

        if not lesson_date:
            lesson_date = str(
                lesson.get("lesson_date", "")
            ).strip()

        status = str(
            old_row.get("status", "pending")
        ).strip()

        # 舊版常見狀態轉換
        status_mapping = {
            "待補課": "pending",
            "已預約": "booked",
            "已完成": "completed",
            "已取消": "cancelled"
        }

        status = status_mapping.get(status, status)

        new_row = {
            "absence_id": old_row.get("absence_id", ""),
            "student_id": old_row.get("student_id", ""),
            "course_id": course_id,
            "lesson_date": lesson_date,
            "lesson_id": lesson_id,
            "reason": old_row.get("reason", ""),
            "status": status
        }

        new_rows.append(new_row)

    write_data(filename, new_rows)


# ==========================================
# 七、讀取資料
# ==========================================

def read_data(filename):

    ensure_data_files()

    path = get_file_path(filename)

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            return []

        return [
            dict(row)
            for row in reader
        ]


# ==========================================
# 八、寫入整份資料
# ==========================================

def write_data(filename, rows):

    if not filename.endswith(".csv"):
        filename += ".csv"

    if filename not in HEADERS:
        raise ValueError(f"不支援的資料檔案：{filename}")

    os.makedirs(DATA_DIR, exist_ok=True)

    headers = HEADERS[filename]
    path = os.path.join(DATA_DIR, filename)

    # 只保留該 CSV 所需要的欄位
    clean_rows = []

    for row in rows:

        clean_row = {}

        for header in headers:

            value = row.get(header, "")

            if value is None:
                value = ""

            clean_row[header] = str(value)

        clean_rows.append(clean_row)

    with open(
        path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=headers
        )

        writer.writeheader()
        writer.writerows(clean_rows)


# ==========================================
# 九、新增一筆資料
# ==========================================

def add_record(filename, record):

    rows = read_data(filename)

    rows.append(record)

    write_data(filename, rows)

    return record


# ==========================================
# 十、產生下一個流水編號
# ==========================================

def next_id(filename, field):

    rows = read_data(filename)

    max_number = 0

    for row in rows:

        value = str(row.get(field, "")).strip()

        if not value:
            continue

        # 支援 A001、S001、L001 等編號
        digits = ""

        for character in reversed(value):

            if character.isdigit():
                digits = character + digits
            else:
                break

        if digits:
            max_number = max(
                max_number,
                int(digits)
            )

    return f"{max_number + 1:03d}"


# ==========================================
# 十一、更新資料
# ==========================================

def update_record(
    filename,
    match_field,
    match_value,
    updates
):

    rows = read_data(filename)

    updated = False

    for row in rows:

        if str(row.get(match_field, "")) == str(match_value):

            row.update(updates)
            updated = True
            break

    if updated:
        write_data(filename, rows)

    return updated


# ==========================================
# 十二、刪除資料
# ==========================================

def delete_record(
    filename,
    match_field,
    match_value
):

    rows = read_data(filename)

    new_rows = [
        row for row in rows
        if str(row.get(match_field, "")) != str(match_value)
    ]

    if len(new_rows) == len(rows):
        return False

    write_data(filename, new_rows)

    return True


# ==========================================
# 十三、依條件搜尋資料
# ==========================================

def find_records(filename, conditions):

    rows = read_data(filename)

    results = []

    for row in rows:

        matched = True

        for field, value in conditions.items():

            if str(row.get(field, "")) != str(value):
                matched = False
                break

        if matched:
            results.append(row)

    return results


# ==========================================
# 十四、取得單筆資料
# ==========================================

def get_record(
    filename,
    match_field,
    match_value
):

    results = find_records(
        filename,
        {match_field: match_value}
    )

    if results:
        return results[0]

    return None


# ==========================================
# 十五、確認資料檔案
# ==========================================

if __name__ == "__main__":

    ensure_data_files()

    print("資料管理模組檢查完成！")
    print("資料夾：", DATA_DIR)

    for filename in HEADERS:

        rows = read_data(filename)

        print(
            f"{filename}：{len(rows)} 筆資料"
        )
