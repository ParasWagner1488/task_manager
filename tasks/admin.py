from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title','owner','date_added']
    search_fields = ['title','description']
    list_filter = ['date_added','owner']
