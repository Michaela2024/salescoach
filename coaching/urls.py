from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('start/', views.start_session, name='start_session'),
    path('session/<int:scenario_id>/', views.session, name='session'),
    path('submit/<int:scenario_id>/', views.submit_response, name='submit_response'),
    path('scorecard/<int:response_id>/', views.scorecard, name='scorecard'),
    path('retry/<int:scenario_id>/', views.retry, name='retry'),
    path('progress/', views.progress, name='progress'),
    path('guide/', views.guide, name='guide'),
]