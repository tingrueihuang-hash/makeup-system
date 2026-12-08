
import data_manager
import booking

from datetime import date


# ==========================================
# 一、星期設定
# ==========================================

WEEKDAY_NAMES = {
    0: "星期一",
    1: "星期二",
    2: "星期三",
    3: "星期四",
    4: "星期五",
    5: "星期六",
    6: "星期日"
}


# ==========================================
# 二、確認行政端權限
# ==========================================

def check_admin(current_user):

    if not current_user:
        print("請先登入系統！")
        return False

    if current_user.get("role") != "admin":
        print("只有行政端可以使用此功能！")
        return False

    return True


# ==========================================
# 三、學生資料管理
# ==========================================

def add_student():

    print("\n========== 新增學生 ==========")

    name = input("學生姓名：").strip()

    if not name:
        print("學生姓名不可空白！")
        return

    class_name = input("學生班級：").strip()

    if not class_name:
        print("學生班級不可空白！")
        return

    students = data_manager.read_data("students.csv")

    # 檢查同名同班學生
    for student in students:

        if (
            student.get("name") == name
            and student.get("class_name") == class_name
        ):

            print("這位學生已經存在！")
            print("學生編號：", student.get("student_id"))
            return

    number = data_manager.next_id(
        "students.csv",
        "student_id"
    )

    student_id = "S" + number

    record = {
        "student_id": student_id,
        "name": name,
        "class_name": class_name
    }

    data_manager.add_record(
        "students.csv",
        record
    )

    print("\n學生新增成功！")
    print("學生編號：", student_id)


def show_students():

    students = data_manager.read_data("students.csv")

    print("\n========== 學生清單 ==========")

    if not students:
        print("目前沒有學生資料。")
        return

    for student in students:

        print(
            f"學生編號：{student.get('student_id')} | "
            f"姓名：{student.get('name')} | "
            f"班級：{student.get('class_name')}"
        )


def choose_student():

    students = data_manager.read_data("students.csv")

    # 排除 CSV 中的空白資料列或不完整資料
    students = [
        student for student in students
        if str(student.get("student_id", "")).strip()
        and str(student.get("name", "")).strip()
        and str(student.get("class_name", "")).strip()
    ]

    if not students:
        print("目前沒有有效的學生資料，請先新增學生。")
        return None

    print("\n========== 選擇學生 ==========")

    for index, student in enumerate(students, start=1):

        print(
            f"{index}. "
            f"{student.get('name')} "
            f"({student.get('class_name')}) "
            f"| {student.get('student_id')}"
        )

    print("0. 返回")

    choice = input("請選擇學生：").strip()

    if choice == "0":
        return None

    if not choice.isdigit():
        print("請輸入正確的數字！")
        return None

    index = int(choice) - 1

    if index < 0 or index >= len(students):
        print("選擇錯誤！")
        return None

    return students[index]


# ==========================================
# 四、選擇課程
# ==========================================

def choose_course(student):

    # 取得學生班級，只顯示相同班級的課程
    student_class = str(
        student.get("class_name", "")
    ).strip()

    if not student_class:
        print("找不到學生班級資料，無法選擇課程。")
        return None

    all_courses = data_manager.read_data("courses.csv")

    # 排除空白列、不完整課程，以及其他班級的課程
    courses = [
        course for course in all_courses
        if str(course.get("course_id", "")).strip()
        and str(course.get("subject", "")).strip()
        and str(course.get("class_name", "")).strip() == student_class
    ]

    if not courses:
        print(f"\n{student_class}目前沒有可選擇的課程。")
        print("請確認 courses.csv 中的班級名稱是否與學生資料完全相同。")
        return None

    print(f"\n========== 選擇課程（{student_class}）==========")

    for index, course in enumerate(courses, start=1):

        print(
            f"{index}. "
            f"{course.get('class_name', '').strip()} "
            f"{course.get('subject', '').strip()} "
            f"| {course.get('weekday', '').strip()} "
            f"| 教師：{course.get('teacher_id', '').strip()}"
        )

    print("0. 返回")

    choice = input("請選擇課程：").strip()

    if choice == "0":
        return None

    if not choice.isdigit():
        print("請輸入正確的數字！")
        return None

    index = int(choice) - 1

    if index < 0 or index >= len(courses):
        print("選擇錯誤！")
        return None

    return courses[index]


# 五、確認請假日期是否符合課程星期
# ==========================================

def validate_lesson_date(course, lesson_date):

    try:
        selected_date = date.fromisoformat(lesson_date)

    except ValueError:
        print("日期格式錯誤，請使用 YYYY-MM-DD。")
        return False

    expected_weekday = str(
        course.get("weekday", "")
    ).strip()

    actual_weekday = WEEKDAY_NAMES[
        selected_date.weekday()
    ]

    if expected_weekday != actual_weekday:

        print("\n請假日期與課程星期不符合！")
        print("課程設定星期：", expected_weekday)
        print("選擇日期星期：", actual_weekday)

        return False

    return True


# ==========================================
# 六、行政端代登學生請假
# ==========================================

def register_absence():

    print("\n========== 學生請假登記 ==========")

    student = choose_student()

    if student is None:
        return

    course = choose_course(student)

    if course is None:
        return

    lesson_date = input(
        "\n請輸入請假日期（YYYY-MM-DD）："
    ).strip()

    if not validate_lesson_date(course, lesson_date):
        return

    reason = input("請假原因：").strip()

    if not reason:
        reason = "未提供原因"

    absences = data_manager.read_data("absences.csv")

    # 防止同一學生同一課程同一天重複登記
    for absence in absences:

        if (
            absence.get("student_id") == student["student_id"]
            and absence.get("course_id") == course["course_id"]
            and absence.get("lesson_date") == lesson_date
            and absence.get("status") != "cancelled"
        ):

            print("\n這位學生這堂課已經有請假紀錄！")
            print("請假編號：", absence.get("absence_id"))
            print("目前狀態：", absence.get("status"))

            return

    # 找出教師是否已經登記這堂課
    lessons = data_manager.read_data("lessons.csv")

    lesson_id = ""

    for lesson in lessons:

        if (
            lesson.get("course_id") == course["course_id"]
            and lesson.get("lesson_date") == lesson_date
        ):

            lesson_id = lesson.get("lesson_id", "")
            break

    absence_id = data_manager.next_id(
        "absences.csv",
        "absence_id"
    )

    new_absence = {
        "absence_id": absence_id,
        "student_id": student["student_id"],
        "course_id": course["course_id"],
        "lesson_date": lesson_date,
        "lesson_id": lesson_id,
        "reason": reason,
        "status": "pending"
    }

    data_manager.add_record(
        "absences.csv",
        new_absence
    )

    print("\n學生請假登記成功！")
    print("請假編號：", absence_id)
    print("學生姓名：", student["name"])
    print("課程：", course["class_name"], course["subject"])
    print("請假日期：", lesson_date)

    if lesson_id:
        print("已連結教師授課紀錄。")
    else:
        print("教師尚未登記授課內容，之後會自動連結。")

    print("目前狀態：待預約補課")


# ==========================================
# 七、查詢待補課清單
# ==========================================

def show_pending_makeups():

    absences = data_manager.read_data("absences.csv")

    students = data_manager.read_data("students.csv")
    courses = data_manager.read_data("courses.csv")

    student_lookup = {
        item["student_id"]: item
        for item in students
    }

    course_lookup = {
        item["course_id"]: item
        for item in courses
    }

    pending = [
        item for item in absences
        if item.get("status") in ["pending", "booked"]
    ]

    print("\n========== 待補課清單 ==========")

    if not pending:
        print("目前沒有待補課資料。")
        return

    for index, absence in enumerate(pending, start=1):

        student = student_lookup.get(
            absence.get("student_id"),
            {}
        )

        course = course_lookup.get(
            absence.get("course_id"),
            {}
        )

        status_name = (
            "尚未預約"
            if absence.get("status") == "pending"
            else "已預約"
        )

        print(
            f"{index}. "
            f"{student.get('name', '未知學生')} | "
            f"{course.get('class_name', '')} "
            f"{course.get('subject', '')} | "
            f"請假日期：{absence.get('lesson_date')} | "
            f"狀態：{status_name}"
        )


# ==========================================
# 八、查詢請假紀錄
# ==========================================

def show_all_absences():

    absences = data_manager.read_data("absences.csv")

    students = data_manager.read_data("students.csv")

    student_lookup = {
        item["student_id"]: item
        for item in students
    }

    print("\n========== 所有請假紀錄 ==========")

    if not absences:
        print("目前沒有請假紀錄。")
        return

    status_mapping = {
        "pending": "待預約",
        "booked": "已預約",
        "completed": "已完成",
        "cancelled": "已取消"
    }

    for absence in absences:

        student = student_lookup.get(
            absence.get("student_id"),
            {}
        )

        status_name = status_mapping.get(
            absence.get("status", ""),
            absence.get("status", "")
        )

        print(
            f"編號：{absence.get('absence_id')} | "
            f"學生：{student.get('name', '未知學生')} | "
            f"請假日期：{absence.get('lesson_date')} | "
            f"狀態：{status_name}"
        )


# ==========================================
# 九、取得可點名的預約紀錄
# ==========================================

def get_attendance_candidates():

    bookings = data_manager.read_data("bookings.csv")

    candidates = [
        item for item in bookings
        if item.get("status") == "booked"
    ]

    candidates.sort(
        key=lambda item: (
            item.get("makeup_date", ""),
            item.get("makeup_time", "")
        )
    )

    return candidates


# ==========================================
# 十、補課點名
# ==========================================

def mark_attendance():

    print("\n========== 補課點名 ==========")

    candidates = get_attendance_candidates()

    if not candidates:
        print("目前沒有待點名的補課預約。")
        return

    students = data_manager.read_data("students.csv")

    student_lookup = {
        item["student_id"]: item
        for item in students
    }

    today = date.today()

    for index, item in enumerate(candidates, start=1):

        student = student_lookup.get(
            item.get("student_id"),
            {}
        )

        print(
            f"{index}. "
            f"{student.get('name', '未知學生')} | "
            f"{item.get('makeup_date')} | "
            f"{item.get('makeup_time')} | "
            f"預約編號：{item.get('booking_id')}"
        )

    print("0. 返回")

    choice = input("請選擇到場學生：").strip()

    if choice == "0":
        return

    if not choice.isdigit():
        print("請輸入正確的數字！")
        return

    index = int(choice) - 1

    if index < 0 or index >= len(candidates):
        print("選擇錯誤！")
        return

    selected = candidates[index]

    # 不允許提前點名未來日期的預約
    try:
        makeup_date = date.fromisoformat(
            selected.get("makeup_date", "")
        )

    except ValueError:
        print("預約日期格式錯誤，請檢查資料。")
        return

    if makeup_date > today:
        print("這筆預約尚未到補課日期，不能提前點名！")
        return

    student = student_lookup.get(
        selected.get("student_id"),
        {}
    )

    print("\n========== 點名確認 ==========")

    print("學生姓名：", student.get("name", "未知學生"))
    print("補課日期：", selected.get("makeup_date"))
    print("補課時間：", selected.get("makeup_time"))

    # 新功能：顯示這次補課要補的內容
    absence = data_manager.get_record(
        "absences.csv",
        "absence_id",
        selected.get("absence_id")
    )

    if absence:

        print(
            "課程：",
            booking.get_course_name(absence.get("course_id")),
            "| 請假日期：",
            absence.get("lesson_date")
        )

        booking.show_lesson_info(
            booking.get_lesson_for_absence(absence)
        )

    print("\n1. 學生已到場")
    print("2. 學生未到（標記未到）")
    print("0. 取消操作")

    action = input("請選擇：").strip()

    if action == "1":

        new_booking_status = "attended"
        new_absence_status = "completed"

    elif action == "2":

        confirm = input(
            "確定將此預約標記為未到？（Y/N）："
        ).strip().upper()

        if confirm != "Y":
            print("已取消點名操作。")
            return

        new_booking_status = "no_show"
        new_absence_status = "pending"

    else:
        print("已取消點名操作。")
        return

    # 先更新預約狀態
    booking_success = data_manager.update_record(
        "bookings.csv",
        "booking_id",
        selected.get("booking_id"),
        {"status": new_booking_status}
    )

    if not booking_success:
        print("預約紀錄更新失敗！")
        return

    # 再更新原請假紀錄
    absence_success = data_manager.update_record(
        "absences.csv",
        "absence_id",
        selected.get("absence_id"),
        {"status": new_absence_status}
    )

    if not absence_success:

        # 若請假資料更新失敗，將預約狀態恢復
        data_manager.update_record(
            "bookings.csv",
            "booking_id",
            selected.get("booking_id"),
            {"status": "booked"}
        )

        print("請假紀錄更新失敗，點名已回復原狀。")
        return

    if new_booking_status == "attended":

        print("\n點名完成！")
        print("預約狀態：已到場")
        print("請假紀錄狀態：已完成")
        print("該筆資料已不再出現在待補課清單。")
        print("歷史紀錄仍會保留。")

    else:

        print("\n已標記為未到。")
        print("預約狀態：未到（名額已釋出）")
        print("請假紀錄狀態：恢復為待預約，可重新安排補課。")


# ==========================================
# 新增、取消學生請假
# ==========================================

def cancel_absence():

    print("\n========== 取消學生請假 ==========")
    print("（學生最後仍來上課，或請假登記錯誤時使用）")

    absences = data_manager.read_data("absences.csv")

    # 只有待預約、已預約的請假可以取消
    candidates = [
        item for item in absences
        if item.get("status") in ["pending", "booked"]
    ]

    if not candidates:
        print("目前沒有可以取消的請假紀錄。")
        return

    status_mapping = {
        "pending": "待預約",
        "booked": "已預約"
    }

    for index, absence in enumerate(candidates, start=1):

        print(
            f"{index}. "
            f"{booking.get_student_name(absence.get('student_id'))} | "
            f"{booking.get_course_name(absence.get('course_id'))} | "
            f"請假日期：{absence.get('lesson_date')} | "
            f"狀態：{status_mapping.get(absence.get('status'), '')}"
        )

    print("0. 返回")

    choice = input("請選擇要取消的請假：").strip()

    if choice == "0":
        return

    if not choice.isdigit():
        print("請輸入正確的數字！")
        return

    index = int(choice) - 1

    if index < 0 or index >= len(candidates):
        print("選擇錯誤！")
        return

    selected = candidates[index]

    # 找出這筆請假目前有效的補課預約
    active_booking = None

    if selected.get("status") == "booked":

        for item in data_manager.read_data("bookings.csv"):

            if (
                item.get("absence_id") == selected.get("absence_id")
                and item.get("status") == "booked"
            ):
                active_booking = item
                break

    if active_booking:

        print(
            "\n這筆請假已預約補課："
            f"{active_booking.get('makeup_date')} "
            f"{active_booking.get('makeup_time')}"
        )
        print("取消請假時，補課預約也會一併取消。")

    confirm = input("確定取消這筆請假嗎？（Y/N）：").strip().upper()

    if confirm != "Y":
        print("已取消操作。")
        return

    # 先取消補課預約（釋出名額）
    if active_booking:

        booking_success = data_manager.update_record(
            "bookings.csv",
            "booking_id",
            active_booking.get("booking_id"),
            {"status": "cancelled"}
        )

        if not booking_success:
            print("補課預約取消失敗，請假未變更。")
            return

    # 再取消請假紀錄
    absence_success = data_manager.update_record(
        "absences.csv",
        "absence_id",
        selected.get("absence_id"),
        {"status": "cancelled"}
    )

    if not absence_success:

        # 失敗時恢復補課預約
        if active_booking:
            data_manager.update_record(
                "bookings.csv",
                "booking_id",
                active_booking.get("booking_id"),
                {"status": "booked"}
            )

        print("請假紀錄更新失敗，已回復原狀。")
        return

    print("\n請假已取消。")

    if active_booking:
        print("對應的補課預約也已取消，名額已釋出。")

    print("歷史紀錄仍會保留（狀態：已取消）。")


# ==========================================
# 十一、補課紀錄查詢
# ==========================================

def show_makeup_history():

    bookings = data_manager.read_data("bookings.csv")

    students = data_manager.read_data("students.csv")

    student_lookup = {
        item["student_id"]: item
        for item in students
    }

    status_mapping = {
        "booked": "已預約",
        "attended": "已到場",
        "no_show": "未到",
        "cancelled": "已取消"
    }

    print("\n========== 補課歷史紀錄 ==========")

    if not bookings:
        print("目前沒有補課紀錄。")
        return

    bookings.sort(
        key=lambda item: (
            item.get("makeup_date", ""),
            item.get("makeup_time", "")
        ),
        reverse=True
    )

    for item in bookings:

        student = student_lookup.get(
            item.get("student_id"),
            {}
        )

        status_name = status_mapping.get(
            item.get("status", ""),
            item.get("status", "")
        )

        print(
            f"預約編號：{item.get('booking_id')} | "
            f"學生：{student.get('name', '未知學生')} | "
            f"日期：{item.get('makeup_date')} | "
            f"時間：{item.get('makeup_time')} | "
            f"狀態：{status_name}"
        )


# ==========================================
# 十二、學生管理選單
# ==========================================

def student_menu():

    while True:

        print("\n========== 學生管理 ==========")
        print("1. 新增學生")
        print("2. 查詢學生")
        print("0. 返回")

        choice = input("請選擇功能：").strip()

        if choice == "1":
            add_student()

        elif choice == "2":
            show_students()

        elif choice == "0":
            break

        else:
            print("選項錯誤！")


# ==========================================
# 十三、行政端主選單
# ==========================================

def administration_menu(current_user):

    if not check_admin(current_user):
        return

    while True:

        print("\n========== 行政管理系統 ==========")

        print("登入帳號：", current_user.get("user_id"))

        print("\n1. 學生資料管理")
        print("2. 學生請假登記")
        print("3. 取消學生請假")
        print("4. 查詢待補課清單")
        print("5. 補課預約管理")
        print("6. 補課點名（到場／未到）")
        print("7. 查詢所有請假紀錄")
        print("8. 查詢補課歷史紀錄")
        print("9. 帳號管理")
        print("0. 登出")

        choice = input("請選擇功能：").strip()

        if choice == "1":

            student_menu()

        elif choice == "2":

            register_absence()

        elif choice == "3":

            cancel_absence()

        elif choice == "4":

            show_pending_makeups()

        elif choice == "5":

            booking.booking_menu(current_user)

        elif choice == "6":

            mark_attendance()

        elif choice == "7":

            show_all_absences()

        elif choice == "8":

            show_makeup_history()

        elif choice == "9":

            import login
            login.manage_accounts(current_user)

        elif choice == "0":

            print("行政端已登出。")
            break

        else:

            print("選項錯誤，請重新輸入。")


# ==========================================
# 十四、單獨測試行政模組
# ==========================================

if __name__ == "__main__":

    data_manager.ensure_data_files()

    print("行政管理模組測試")

    administration_menu({
        "user_id": "ADMIN",
        "role": "admin"
    })
