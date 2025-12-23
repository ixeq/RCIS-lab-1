from django.contrib import admin
from .models import Question, Choice, Vote


class ChoiceInLine(admin.TabularInline):
    model = Choice
    extra = 3


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'pub_date', 'lifetime_hours', 'is_active')
    readonly_fields = ('is_active',)

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('choice_text', 'question')

@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'question', 'choice', 'voted_at')
    list_filter = ('question', 'voted_at')


