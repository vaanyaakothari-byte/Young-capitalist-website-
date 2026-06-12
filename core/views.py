from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Investment, DictionaryTerm, NewsArticle, Challenge, StudentResponse, ThesisReport
from .ai_helpers import calibrate_student_reasoning

def home(request):
    latest_news = NewsArticle.objects.order_by('-published_at')[:3]
    featured_investments = Investment.objects.order_by('?')[:3]
    recent_challenges = Challenge.objects.all()[:2]
    
    # Investment of the Day logic
    investment_of_the_day = None
    if latest_news:
        for news in latest_news:
            if news.affected_investments.exists():
                investment_of_the_day = news.affected_investments.first()
                break
                
    # Fallback if no recent news mapped investments
    if not investment_of_the_day:
        investment_of_the_day = Investment.objects.filter(investment_type='STOCK').order_by('?').first()
        if not investment_of_the_day:
            investment_of_the_day = Investment.objects.first()
    
    context = {
        'latest_news': latest_news,
        'featured_investments': featured_investments,
        'recent_challenges': recent_challenges,
        'investment_of_the_day': investment_of_the_day,
    }
    return render(request, 'home.html', context)

def investments(request):
    investments = Investment.objects.all()
    return render(request, 'investments.html', {'investments': investments})

def investment_detail(request, symbol):
    if not symbol or not symbol.strip():
        messages.error(request, "Investment not found.")
        return redirect('investments')
        
    try:
        investment = Investment.objects.get(symbol__iexact=symbol)
    except Investment.DoesNotExist:
        messages.error(request, "Investment not found.")
        return redirect('investments')
        
    related_news = investment.newsarticle_set.all().order_by('-published_at')
    context = {
        'investment': investment,
        'related_news': related_news,
    }
    return render(request, 'investment_detail.html', context)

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
                'admin_feedback': "AI Calibration Complete",
                'ai_data': calibration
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

import PyPDF2
from .ai_helpers import analyze_thesis_pdf

@login_required
def request_thesis_review(request, thesis_id):
    report = get_object_or_404(ThesisReport, id=thesis_id, user=request.user)
    if request.method == 'POST':
        if report.report_file:
            try:
                reader = PyPDF2.PdfReader(report.report_file)
                text = ""
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
                    if len(text) > 8000:
                        break
                
                analysis = analyze_thesis_pdf(text)
                if analysis:
                    report.ai_data = analysis
                    report.save()
                    messages.success(request, "AI Review Complete! Check your structural analysis below.")
                else:
                    messages.error(request, "AI analysis failed. Please try again later.")
            except Exception as e:
                messages.error(request, f"Failed to analyze PDF: {e}")
        else:
            messages.error(request, "No PDF found to analyze.")
    return redirect('thesis_dashboard')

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

from django.contrib.admin.views.decorators import staff_member_required
from django.core.management import call_command
from django.contrib import messages
from django.shortcuts import redirect

@staff_member_required
def admin_quick_action(request):
    if request.method == 'POST':
        command = request.POST.get('command')
        if command == 'fetch_news':
            try:
                call_command('fetch_news')
                messages.success(request, 'News fetched successfully!')
            except Exception as e:
                messages.error(request, f'Error fetching news: {e}')
    return redirect('admin:index')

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

def dictionary_api(request):
    terms = DictionaryTerm.objects.all()
    data = []
    for term in terms:
        data.append({
            "term": term.term,
            "definition": term.definition_simplified
        })
    return JsonResponse({"terms": data})
