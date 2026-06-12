import google.generativeai as genai
import os
import json
import logging

from django.conf import settings
import random

logger = logging.getLogger(__name__)

def configure_gemini():
    api_key = os.environ.get('GEMINI_API_KEY') or getattr(settings, 'GEMINI_API_KEY', None)
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def generate_json_from_gemini(prompt):
    if not configure_gemini():
        logger.error("Gemini API Key not configured. Failing.")
        raise Exception("Gemini API Key not configured")
    try:
        model = genai.GenerativeModel('gemini-3.5-flash')
        response = model.generate_content(
            prompt + "\nReturn ONLY raw JSON. No markdown code blocks, no backticks, just valid parseable JSON. Do not include '```json' at the start or '```' at the end."
        )
        text = response.text.strip()
        
        # Clean markdown formatting if present
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        return json.loads(text)
    except Exception as e:
        logger.exception(f"Gemini API Error or JSON Parsing Error: {e}")
        return None

def generate_investment_profile(name):
    prompt = f"""
    You are a financial educator teaching Indian students aged 14-18. Tone: Engaging, like Morning Brew or Duolingo. Zero jargon unless explained.
    Analyze the investment '{name}'.
    Provide the output in JSON format with these exact keys:
    "what_it_is": "Explain what this investment actually is in 2-3 sentences.",
    "why_it_matters": "Explain why this matters in the Indian market/world in 2-3 sentences.",
    "how_it_works": "Explain how it generates returns or how it operates in 2-3 sentences.",
    "risks": "Identify the top 2 risks to this investment.",
    "beginner_takeaways": "Summarize the 3 most important things a 14-year-old should remember about this.",
    "investment_type": "One of: STOCK, COMMODITY, ETF, MUTUAL_FUND, BOND, GOVERNMENT_SCHEME, INDEX, OTHER",
    "sector": "The main sector it belongs to (e.g., Energy, Tech, Finance, Precious Metals, Government, Market Index)."
    
    If it is a STOCK, also include:
    "ticker": "The NSE/BSE ticker symbol if applicable",
    "industry": "Specific industry"
    
    If it is a COMMODITY, also include:
    "commodity_type": "e.g., Precious Metal, Energy, Agricultural"
    
    If it is a GOVERNMENT_SCHEME, also include:
    "eligibility": "Who can invest?",
    "lock_in_period": "How long is the money locked?",
    "tax_benefits": "Any tax benefits under section 80C?"
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to generate investment profile")
    return res

def generate_dictionary_definition(term):
    prompt = f"""
    Explain the financial term '{term}' in plain-English for a 14-year-old.
    Use an engaging, friendly, and non-intimidating tone (like Duolingo/Notion style).
    Provide the output in JSON format with these exact keys:
    "definition_simplified": "A simple 1-2 sentence explanation using basic language.",
    "example_scenario": "A concrete, relatable real-world example (e.g. selling lemonade, buying shoes, pocket money) to illustrate the term in action."
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to generate dictionary definition")
    return res

def generate_news_impact(headline, summary=""):
    prompt = f"""
    You are a financial educator teaching Indian students aged 14-18. Tone: Engaging, like Morning Brew or Duolingo. Zero jargon unless explained.
    Analyze this news headline: "{headline}"
    Article Summary/Context: "{summary}"
    
    Provide the output in JSON format with these exact keys:
    "cause_effect": "A strong cause-and-effect reasoning linking the headline to the Indian market in 2-3 sentences.",
    "sector_affected": "The name of the main sector affected in India (e.g., Tech, Energy, Retail, Automotive, Agriculture, Real Estate).",
    "suggested_investments": "A list of 1 to 3 specific Indian investments (e.g. ['Reliance Industries', 'Gold', 'Nifty 50', 'PPF']) affected by this news, as a list of strings.",
    "why_students_care": "Explain exactly why this news matters to an Indian high school student's future wallet, job prospects, or daily life in India.",
    "india_relevance": <Integer 0-100 indicating how relevant this is to the Indian stock market/economy>,
    "importance_score": <Integer 1-100 indicating how impactful this event is for India>
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to generate news impact")
    return res

def generate_challenge_from_news(headline, summary, cause_effect):
    prompt = f"""
    Create a scenario-based, multiple-choice quiz question tied to this news article.
    Headline: "{headline}"
    Summary: "{summary}"
    Cause & Effect: "{cause_effect}"
    
    The question must test a high school student's reasoning on the economic/financial impact of this specific event.
    Provide the output in JSON format with these exact keys:
    "title": "A short catchy title for the challenge.",
    "scenario_description": "A 3-4 sentence scenario story setting up the problem. Make it engaging.",
    "option_a": "First option.",
    "option_b": "Second option.",
    "option_c": "Third option.",
    "correct_option": "The letter of the correct option: 'A', 'B', or 'C'.",
    "ideal_reasoning": "A simple 2-3 sentence explanation of why the correct option is right. Teach cause and effect, investing logic, and economic thinking. Avoid trivial fact-recall."
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to generate challenge")
    return res

def generate_challenge(concept):
    prompt = f"""
    Create a scenario-based, multiple-choice quiz question tied to the concept '{concept}'.
    The question must test a high school student's reasoning (why they make a decision, not just the direction).
    Provide the output in JSON format with these exact keys:
    "title": "A short catchy title for the challenge.",
    "scenario_description": "A 3-4 sentence scenario story setting up the problem. Make it engaging.",
    "option_a": "First option.",
    "option_b": "Second option.",
    "option_c": "Third option.",
    "correct_option": "The letter of the correct option: 'A', 'B', or 'C'.",
    "ideal_reasoning": "A simple 2-3 sentence explanation of why the correct option is right, explaining the underlying economic/financial concept."
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to generate challenge")
    return res

def calibrate_student_reasoning(scenario, selected, correct, reasoning, ideal):
    prompt = f"""
    Act as a world-class financial educator at Wharton. Your audience is 14-18 year old high school students. Tone: Engaging, like Morning Brew or Duolingo. Zero jargon unless explained.
    A student has answered a multiple choice challenge question.
    Scenario: {scenario}
    Student selected: {selected}
    Correct option: {correct}
    Student's reasoning: {reasoning}
    Ideal reasoning: {ideal}
    
    Evaluate whether the student's logic and reasoning are correct.
    Provide the output in JSON format with these exact keys:
    "score": <An integer from 0 to 100 representing reasoning quality>,
    "strengths": "What was smart about their logic? (1-2 sentences)",
    "weaknesses": "Where did their reasoning fall apart or make assumptions? (1-2 sentences)",
    "missing_factors": "What macroeconomic or business factors did they fail to consider? (1-2 sentences)",
    "improvement": "Actionable advice on how to think like a seasoned investor next time. (1-2 sentences)"
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to calibrate reasoning")
    try:
        res["score"] = int(res.get("score", 0))
        return res
    except ValueError as e:
        logger.error(f"Failed to parse calibration score from Gemini: {e}")
        raise Exception("Invalid score format returned by Gemini")

def analyze_thesis_pdf(text):
    prompt = f"""
    Act as a world-class financial educator at Wharton. Your audience is 14-18 year old high school students. Tone: Engaging and professional.
    Analyze the following financial report/thesis submitted by a student.
    
    Report Text:
    {text[:8000]} # Limit to 8000 chars for API safety
    
    Provide the output in JSON format with these exact keys:
    "executive_summary": "A sharp, 3-sentence summary of their core argument.",
    "structural_analysis": "Critique the report's structure, argument strength, and use of data. Identify 2 strong points and 1 area for improvement."
    """
    res = generate_json_from_gemini(prompt)
    if not res:
        raise Exception("Failed to analyze thesis")
    return res
