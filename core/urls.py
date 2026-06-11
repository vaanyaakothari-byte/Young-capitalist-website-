from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('investments/', views.investments, name='investments'),
    path('investments/<str:ticker>/', views.stock_detail, name='stock_detail'),
    path('dictionary/', views.dictionary, name='dictionary'),
    path('news/', views.news, name='news'),
    path('challenges/', views.challenges, name='challenges'),
    path('challenges/<int:challenge_id>/submit/', views.submit_challenge, name='submit_challenge'),
    path('thesis/', views.thesis_dashboard, name='thesis_dashboard'),
    path('thesis/submit/', views.submit_thesis, name='submit_thesis'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
]
