from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Stock, DictionaryTerm, NewsArticle, Challenge, StudentResponse, ThesisReport
from .ai_helpers import calibrate_student_reasoning

def home(request):
    latest_news = NewsArticle.objects.order_by('-published_at')[:3]
    featured_stocks = Stock.objects.order_by('?')[:3]
    recent_challenges = Challenge.objects.all()[:2]
    context = {
        'latest_news': latest_news,
        'featured_stocks': featured_stocks,
        'recent_challenges': recent_challenges,
    }
    return render(request, 'home.html', context)

def investments(request):
    stocks = Stock.objects.all()
    return render(request, 'investments.html', {'stocks': stocks})

def stock_detail(request, ticker):
    stock = get_object_or_404(Stock, ticker__iexact=ticker)
    related_news = stock.newsarticle_set.all().order_by('-published_at')
    context = {
        'stock': stock,
        'related_news': related_news,
    }
    return render(request, 'stock_detail.html', context)

def dictionary(request):
    query = request.GET.get('q', '')
    if query:
        terms = DictionaryTerm.objects.filter(
            Q(term__icontains=query) | Q(definition_simplified__icontains=query)
        ).order_by('term')
    else:
        terms = DictionaryTerm.objects.all().order_by('term')
    return render(request, 'dictionary.html', {'terms': terms, 'query': query})

def news(request):
    articles = NewsArticle.objects.all().order_by('-published_at')
    return render(request, 'news.html', {'articles': articles})

@login_required
def challenges(request):
    all_challenges = Challenge.objects.all()
    responses = StudentResponse.objects.filter(user=request.user)
    responded_challenge_ids = responses.values_list('challenge_id', flat=True)
    
    response_map = {r.challenge_id: r for r in responses}
    
    challenge_data = []
    for c in all_challenges:
        has_responded = c.id in responded_challenge_ids
        resp = response_map.get(c.id, None)
        challenge_data.append({
            'challenge': c,
            'has_responded': has_responded,
            'response': resp
        })
        
    return render(request, 'challenges.html', {'challenges': challenge_data})

@login_required
def submit_challenge(request, challenge_id):
    if request.method == 'POST':
        challenge = get_object_or_404(Challenge, id=challenge_id)
        selected_option = request.POST.get('selected_option', '').strip().upper()
        student_reasoning = request.POST.get('student_reasoning', '').strip()
        
        if not selected_option or not student_reasoning:
            messages.error(request, "Please select an answer and write your reasoning.")
            return redirect('challenges')
            
        calibration = calibrate_student_reasoning(
            scenario=challenge.scenario_description,
            selected=selected_option,
            correct=challenge.correct_option,
            reasoning=student_reasoning,
            ideal=challenge.ideal_reasoning
        )
        
        response, created = StudentResponse.objects.update_or_create(
            user=request.user,
            challenge=challenge,
            defaults={
                'selected_option': selected_option,
                'student_reasoning': student_reasoning,
                'score': calibration.get('score', 0),
                'admin_feedback': calibration.get('feedback', '')
            }
        )
        
        if created:
            messages.success(request, f"Challenge submitted! Reasoning calibration score: {response.score}%")
        else:
            messages.success(request, f"Challenge updated! Reasoning calibration score: {response.score}%")
            
    return redirect('challenges')

@login_required
def thesis_dashboard(request):
    reports = ThesisReport.objects.filter(user=request.user).order_by('-submitted_at')
    return render(request, 'thesis_dashboard.html', {'reports': reports})

@login_required
def submit_thesis(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        topic = request.POST.get('topic', '').strip()
        report_file = request.FILES.get('report_file')
        
        if not title or not topic or not report_file:
            messages.error(request, "Please fill in all fields and upload a PDF report.")
            return render(request, 'thesis_submit.html')
            
        ThesisReport.objects.create(
            user=request.user,
            title=title,
            topic=topic,
            report_file=report_file,
            status='Draft'
        )
        messages.success(request, "Your financial report has been submitted successfully for review!")
        return redirect('thesis_dashboard')
        
    return render(request, 'thesis_submit.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to Young Capitalists! Registration successful.")
            return redirect('home')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('home')
