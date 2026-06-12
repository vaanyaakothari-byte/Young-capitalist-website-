from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('investments/', views.investments, name='investments'),
    path('investment/<str:symbol>/', views.investment_detail, name='investment_detail'),
    path('dictionary/', views.dictionary, name='dictionary'),
    path('dictionary/api/', views.dictionary_api, name='dictionary_api'),
    path('news/', views.news, name='news'),
    path('challenges/', views.challenges, name='challenges'),
    path('challenges/<int:challenge_id>/submit/', views.submit_challenge, name='submit_challenge'),
    path('thesis/', views.thesis_dashboard, name='thesis_dashboard'),
    path('thesis/submit/', views.submit_thesis, name='submit_thesis'),
    path('thesis/<int:thesis_id>/review/', views.request_thesis_review, name='request_thesis_review'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('admin-quick-action/', views.admin_quick_action, name='admin_quick_action'),
]
