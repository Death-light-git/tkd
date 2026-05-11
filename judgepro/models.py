from django.conf import settings
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Profile(models.Model):
    ROLE_JUDGE = 'judge'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [(ROLE_JUDGE, 'Judge'), (ROLE_ADMIN, 'Admin')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_JUDGE)
    avatar_initials = models.CharField(max_length=4, blank=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.get_role_display()})'

class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    def __str__(self): return self.name

class Topic(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='topics')
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    class Meta: unique_together = ('category', 'name')
    def __str__(self): return f'{self.category} / {self.name}'

class Question(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name='questions')
    prompt = models.TextField()
    explanation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.prompt[:80]

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    def __str__(self): return self.text

class VideoQuiz(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    video_file = models.FileField(upload_to='quiz_videos/')
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class VideoQuizQuestion(models.Model):
    video_quiz = models.ForeignKey(VideoQuiz, on_delete=models.CASCADE, related_name='timeline_questions')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    timestamp_seconds = models.PositiveIntegerField(help_text='Exact second where video pauses')
    duration_seconds = models.PositiveIntegerField(default=10, validators=[MinValueValidator(3), MaxValueValidator(120)])
    order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ['timestamp_seconds', 'order']
    def __str__(self): return f'{self.video_quiz} @ {self.timestamp_seconds}s'

class InformativeVideo(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    video_file = models.FileField(upload_to='informative_videos/')
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class WatchProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(InformativeVideo, on_delete=models.CASCADE, related_name='watch_progress')
    percent_watched = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: unique_together = ('user', 'video')

class QuizResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_results')
    video_quiz = models.ForeignKey(VideoQuiz, on_delete=models.CASCADE, related_name='results')
    score = models.FloatField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    total_count = models.PositiveIntegerField(default=0)
    breakdown = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.user} - {self.video_quiz} - {self.score:.0f}%'

class QuizAnswer(models.Model):
    result = models.ForeignKey(QuizResult, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    selected_choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    answered_in_seconds = models.FloatField(default=0)
