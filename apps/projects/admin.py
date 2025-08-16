from django.contrib import admin
from django.utils.html import format_html
from .models import Organization, Project, Task, TaskComment


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'contact_email', 'created_at', 'project_count']
    list_filter = ['created_at']
    search_fields = ['name', 'slug', 'contact_email']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def project_count(self, obj):
        return obj.projects.count()
    project_count.short_description = 'Projects'


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'status', 'due_date', 'task_count', 'completion_rate', 'created_at']
    list_filter = ['status', 'organization', 'created_at', 'due_date']
    search_fields = ['name', 'description', 'organization__name']
    readonly_fields = ['created_at', 'updated_at', 'task_count', 'completed_tasks_count', 'completion_rate']
    ordering = ['-created_at']
    autocomplete_fields = ['organization']

    def task_count(self, obj):
        return obj.task_count
    task_count.short_description = 'Tasks'

    def completion_rate(self, obj):
        return f"{obj.completion_rate}%"
    completion_rate.short_description = 'Completion'


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'priority', 'assignee_email', 'due_date', 'created_at']
    list_filter = ['status', 'priority', 'project__organization', 'created_at', 'due_date']
    search_fields = ['title', 'description', 'assignee_email', 'project__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['priority', '-created_at']
    autocomplete_fields = ['project']
    list_editable = ['status', 'priority']


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'author_email', 'content_preview', 'created_at']
    list_filter = ['created_at', 'task__project__organization']
    search_fields = ['content', 'author_email', 'task__title']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    autocomplete_fields = ['task']

    def content_preview(self, obj):
        return format_html(
            '<div style="max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{}</div>',
            obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
        )
    content_preview.short_description = 'Content'
