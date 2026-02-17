from django import forms

from .models import Assessment, Course, CourseGoal, GoalContentMapping, Mapping, TeachingContent


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["name", "semester", "class_name", "teacher"]


class CourseGoalForm(forms.ModelForm):
    class Meta:
        model = CourseGoal
        fields = ["code", "name", "goal_type", "parent", "threshold_override"]


class TeachingContentForm(forms.ModelForm):
    class Meta:
        model = TeachingContent
        fields = ["title", "description"]


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ["name", "type", "full_score"]


class MappingForm(forms.ModelForm):
    class Meta:
        model = Mapping
        fields = ["goal", "assessment", "weight"]


class GoalContentMappingForm(forms.ModelForm):
    class Meta:
        model = GoalContentMapping
        fields = ["goal", "content"]
