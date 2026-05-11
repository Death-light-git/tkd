from collections import defaultdict
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import *

def is_admin(user):
    return getattr(getattr(user, 'profile', None), 'role', '') == Profile.ROLE_ADMIN

class WalledGardenLoginView(LoginView):
    template_name = 'judgepro/login.html'

@login_required
def logout_confirm(request):
    return render(request, 'judgepro/logout_confirm.html')

@login_required
def dashboard(request):
    if is_admin(request.user):
        judges = User.objects.filter(profile__role=Profile.ROLE_JUDGE).order_by('first_name','username')
        results = QuizResult.objects.select_related('user','video_quiz').order_by('-created_at')[:10]
        return render(request, 'judgepro/admin_dashboard.html', {'judges': judges, 'results': results})
    quizzes = VideoQuiz.objects.filter(is_published=True).order_by('-created_at')
    lessons = InformativeVideo.objects.filter(is_published=True).order_by('-created_at')
    recent = request.user.quiz_results.select_related('video_quiz').order_by('-created_at')[:5]
    return render(request, 'judgepro/judge_dashboard.html', {'quizzes': quizzes, 'lessons': lessons, 'recent': recent})

@login_required
def quiz_player(request, pk):
    quiz = get_object_or_404(VideoQuiz, pk=pk, is_published=True)
    timeline = []
    for item in quiz.timeline_questions.select_related('question','question__topic').prefetch_related('question__choices'):
        timeline.append({
            'id': item.id,
            'timestamp': item.timestamp_seconds,
            'duration': item.duration_seconds,
            'prompt': item.question.prompt,
            'topic': item.question.topic.name,
            'choices': [{'id': c.id, 'text': c.text} for c in item.question.choices.all()]
        })
    return render(request, 'judgepro/quiz_player.html', {'quiz': quiz, 'timeline': timeline})

@login_required
@require_POST
def submit_quiz(request, pk):
    quiz = get_object_or_404(VideoQuiz, pk=pk, is_published=True)
    answers = request.POST
    total = quiz.timeline_questions.count()
    correct = 0
    breakdown = defaultdict(lambda: {'correct':0, 'total':0, 'accuracy':0})
    result = QuizResult.objects.create(user=request.user, video_quiz=quiz, total_count=total)
    for item in quiz.timeline_questions.select_related('question','question__topic'):
        selected_id = answers.get(f'q_{item.id}')
        selected = Choice.objects.filter(id=selected_id, question=item.question).first() if selected_id else None
        is_correct_answer = bool(selected and selected.is_correct)
        correct += 1 if is_correct_answer else 0
        topic = item.question.topic.name
        breakdown[topic]['total'] += 1
        breakdown[topic]['correct'] += 1 if is_correct_answer else 0
        QuizAnswer.objects.create(result=result, question=item.question, selected_choice=selected, is_correct=is_correct_answer)
    for topic, data in breakdown.items():
        data['accuracy'] = round((data['correct'] / data['total']) * 100, 1) if data['total'] else 0
    result.correct_count = correct
    result.score = round((correct / total) * 100, 1) if total else 0
    result.breakdown = dict(breakdown)
    result.save()
    return redirect('quiz_result', pk=result.pk)

@login_required
def quiz_result(request, pk):
    result = get_object_or_404(QuizResult, pk=pk)
    if result.user != request.user and not is_admin(request.user):
        return redirect('dashboard')
    weaknesses = [k for k,v in result.breakdown.items() if v.get('accuracy',0) < 60]
    return render(request, 'judgepro/quiz_result.html', {'result': result, 'weaknesses': weaknesses})

@login_required
def lesson_player(request, pk):
    video = get_object_or_404(InformativeVideo, pk=pk, is_published=True)
    progress, _ = WatchProgress.objects.get_or_create(user=request.user, video=video)
    return render(request, 'judgepro/lesson_player.html', {'video': video, 'progress': progress})

@login_required
@require_POST
def save_progress(request, pk):
    video = get_object_or_404(InformativeVideo, pk=pk, is_published=True)
    try:
        percent = max(0, min(100, float(request.POST.get('percent', 0))))
    except ValueError:
        return HttpResponseBadRequest('Invalid percent')
    progress, _ = WatchProgress.objects.get_or_create(user=request.user, video=video)
    if percent > progress.percent_watched:
        progress.percent_watched = percent
        progress.save()
    return JsonResponse({'ok': True, 'percent': progress.percent_watched})

@login_required
@user_passes_test(is_admin)
def judge_detail(request, user_id):
    judge = get_object_or_404(User, pk=user_id, profile__role=Profile.ROLE_JUDGE)
    results = judge.quiz_results.select_related('video_quiz').order_by('-created_at')
    topic_totals = defaultdict(lambda: {'correct':0, 'total':0, 'accuracy':0})
    for result in results:
        for topic, data in result.breakdown.items():
            topic_totals[topic]['correct'] += data.get('correct',0)
            topic_totals[topic]['total'] += data.get('total',0)
    for data in topic_totals.values():
        data['accuracy'] = round((data['correct']/data['total'])*100,1) if data['total'] else 0
    return render(request, 'judgepro/judge_detail.html', {'judge': judge, 'results': results, 'topic_totals': dict(topic_totals)})
