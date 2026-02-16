from decimal import Decimal

from django.db import transaction

from apps.courses.models import Course, Mapping

from .models import Attainment, Score, Student


def _normalize_score(score: Decimal, full_score: Decimal) -> Decimal:
    if full_score == 0:
        return Decimal("0")
    return (score / full_score) * Decimal("100")


@transaction.atomic
def calculate_course_attainment(course: Course) -> None:
    mappings = (
        Mapping.objects.filter(goal__course=course)
        .select_related("goal", "assessment")
        .all()
    )
    if not mappings:
        return

    student_ids = Score.objects.filter(assessment__course=course).values_list(
        "student_id", flat=True
    )
    students = Student.objects.filter(id__in=student_ids)

    for student in students:
        scores = {
            s.assessment_id: s
            for s in Score.objects.filter(student=student, assessment__course=course)
        }
        goals = {}
        for m in mappings:
            goals.setdefault(m.goal_id, []).append(m)

        for goal_id, goal_mappings in goals.items():
            total_weight = Decimal("0")
            weighted_sum = Decimal("0")
            for m in goal_mappings:
                score_obj = scores.get(m.assessment_id)
                if not score_obj:
                    continue
                full_score = (
                    score_obj.full_score
                    if score_obj.full_score is not None
                    else Decimal(str(m.assessment.full_score))
                )
                score_norm = _normalize_score(Decimal(score_obj.score), Decimal(full_score))
                weight = Decimal(m.weight)
                weighted_sum += score_norm * weight
                total_weight += weight
            if total_weight == 0:
                value = Decimal("0")
            else:
                value = weighted_sum / (Decimal("100") * total_weight)
                value = value * Decimal("100")

            Attainment.objects.update_or_create(
                student=student,
                goal_id=goal_id,
                defaults={"value": value.quantize(Decimal("0.01"))},
            )
