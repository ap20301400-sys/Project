from django.contrib import admin

from .models import (Profile, Subject, StudyRequest, PartnerRequest,
                     Friendship, Message, StudySession)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'city', 'status')
    list_filter = ('status', 'city')
    search_fields = ('user__username', 'full_name', 'city')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(StudyRequest)
class StudyRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'exam_type', 'exam_date', 'is_active')
    list_filter = ('exam_type', 'format', 'is_active', 'subject')
    search_fields = ('user__username', 'subject__name', 'goal')
    date_hierarchy = 'exam_date'


@admin.register(PartnerRequest)
class PartnerRequestAdmin(admin.ModelAdmin):
    list_display = ('from_user', 'to_user', 'study_request', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('from_user__username', 'to_user__username')


@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    list_display = ('from_user', 'to_user', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('from_user__username', 'to_user__username')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'friendship', 'short_text', 'created_at')
    search_fields = ('sender__username', 'text')

    @admin.display(description='Текст')
    def short_text(self, obj):
        return obj.text[:50]


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('topic', 'partner_request', 'created_by', 'start_time')
    list_filter = ('start_time',)
    search_fields = ('topic', 'created_by__username')