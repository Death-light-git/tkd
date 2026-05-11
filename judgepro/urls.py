from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import *
urlpatterns = [
    path('login/', WalledGardenLoginView.as_view(), name='login'),
    path('logout/confirm/', logout_confirm, name='logout_confirm'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('', dashboard, name='dashboard'),
    path('quiz/<int:pk>/', quiz_player, name='quiz_player'),
    path('quiz/<int:pk>/submit/', submit_quiz, name='submit_quiz'),
    path('result/<int:pk>/', quiz_result, name='quiz_result'),
    path('lesson/<int:pk>/', lesson_player, name='lesson_player'),
    path('lesson/<int:pk>/progress/', save_progress, name='save_progress'),
    path('judge/<int:user_id>/', judge_detail, name='judge_detail'),
]
