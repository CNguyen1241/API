from flask import Flask, render_template, request, jsonify
from collections import OrderedDict
import json


app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("file")

        if not file:
            return jsonify({
                "status": "error",
                "message": "Không có file được upload"
            })

        try:
            data = json.load(file)
            students = data.get("students", [])

            if not isinstance(students, list):
                raise ValueError

            total = len(students)

            seen = set()
            duplicates = []
            unique_students = []

            for s in students:
                sid = s.get("student_id")
                if not sid:
                    raise ValueError

                if sid in seen:
                    duplicates.append(s)
                else:
                    seen.add(sid)
                    unique_students.append(s)
            for s in students:
                if not all(k in s for k in ("student_id", "name", "age", "gender")):
                    return jsonify({
                        "status": "error",
                        "message": "Dữ liệu sinh viên thiếu trường thông tin."
                    }), 400

                sid = s["student_id"]
                name = s["name"]

                # ❌ ID trùng nhưng tên khác → lỗi
                if sid in id_to_name and id_to_name[sid] != name:
                    return jsonify({
                        "status": "error",
                        "message": f"Student ID {sid} bị trùng nhưng tên không nhất quán."
                    }), 400

                id_to_name[sid] = name

                if sid in seen_ids:
                    duplicates.append(s)
                else:
                    seen_ids.add(sid)

            eligible = [
                s for s in unique_students if s.get("age", 100) < 23
            ]
            
            return jsonify({
                "status": "success",
                "message": "Danh sach da duoc xu li thanh cong",
                "total_students": total,
                "students_eligible_for_free_ticket": eligible,
                "duplicate_students": duplicates
            })

        except Exception:
            return jsonify({
                "status": "error",
                "message": "Du lieu khong hop le. Vui long kiem tra lai!"
            })

    return render_template("index.html")
 

if __name__ == "__main__":
    app.run(debug=True)
