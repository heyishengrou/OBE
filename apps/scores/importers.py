from decimal import Decimal

from openpyxl import load_workbook

from apps.courses.models import Assessment, Course

from .models import Score, Student


class ExcelScoreImporter:
    REQUIRED_HEADERS = ["学号", "姓名", "考核项名称", "得分", "满分"]

    def __init__(self, course: Course, file_path: str):
        self.course = course
        self.file_path = file_path

    def import_scores(self) -> int:
        wb = load_workbook(filename=self.file_path)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return 0
        headers = [str(c).strip() if c is not None else "" for c in rows[0]]
        for h in self.REQUIRED_HEADERS:
            if h not in headers:
                raise ValueError(f"缺少表头：{h}")

        idx = {h: headers.index(h) for h in self.REQUIRED_HEADERS}
        count = 0
        for row in rows[1:]:
            student_no = str(row[idx["学号"]]).strip()
            name = str(row[idx["姓名"]]).strip()
            assessment_name = str(row[idx["考核项名称"]]).strip()
            score_val = Decimal(str(row[idx["得分"]]))
            full_val = row[idx["满分"]]
            assessment = Assessment.objects.filter(
                course=self.course, name=assessment_name
            ).first()
            if not assessment:
                raise ValueError(f"考核项不存在：{assessment_name}")

            student, _ = Student.objects.get_or_create(
                student_no=student_no, defaults={"name": name}
            )
            if name and student.name != name:
                student.name = name
                student.save(update_fields=["name"])

            Score.objects.update_or_create(
                student=student,
                assessment=assessment,
                defaults={
                    "score": score_val,
                    "full_score": Decimal(str(full_val)) if full_val else None,
                },
            )
            count += 1
        return count
