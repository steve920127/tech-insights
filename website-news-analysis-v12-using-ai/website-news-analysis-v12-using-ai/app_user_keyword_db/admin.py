from django.contrib import admin

from django.contrib import admin
from .models import NewsData
from .models import Student


# Register your models here.
@admin.register(NewsData)
class NewsDataAdmin(admin.ModelAdmin):
    list_display = ("category", "title", "date")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "age")
