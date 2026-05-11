from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import *

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0

class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('prompt', 'topic')
    list_filter = ('topic__category', 'topic')
    search_fields = ('prompt',)
    inlines = [ChoiceInline]

class TimelineInline(admin.TabularInline):
    model = VideoQuizQuestion
    extra = 1
    autocomplete_fields = ['question']

@admin.register(VideoQuiz)
class VideoQuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_published', 'created_at')
    list_filter = ('is_published',)
    inlines = [TimelineInline]

admin.site.register(Category)
admin.site.register(Topic)
admin.site.register(InformativeVideo)
admin.site.register(WatchProgress)
admin.site.register(QuizResult)
admin.site.register(QuizAnswer)
