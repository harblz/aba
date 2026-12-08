from django.contrib import admin

from .forms import TaskForm
from .models import *


# Register your models here.
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    pass


@admin.register(ContentArea)
class ContentAreaAdmin(admin.ModelAdmin):
    ordering = ["slug"]
    fields = ["license", "section", ("letter", "area"), "weight"]
    search_fields = ["slug"]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    form = TaskForm

    class Media:
        js = ["js/htmx.min.js", "django-htmx.js"]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    exclude = ('slug',) #TODO this does nothing.
    fields = ["course", "area", "page", "title", "content"]
