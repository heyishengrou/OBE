from django import forms

from .models import Assessment, Course, CourseGoal, Mapping


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["name", "semester", "class_name", "teacher"]


class CourseGoalForm(forms.ModelForm):
    class Meta:
        model = CourseGoal
        fields = ["code", "name", "threshold_override"]


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ["name", "type", "full_score"]


class MappingForm(forms.ModelForm):
    class Meta:
        model = Mapping
        fields = ["goal", "assessment", "weight"]
