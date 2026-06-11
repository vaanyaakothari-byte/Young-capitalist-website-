import google.generativeai as genai
import os
import json

def configure_gemini():
    api_key = os.environ.get('GEMINI_API_KEY')
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def generate_json_from_gemini(prompt):
    if not configure_gemini():
        return None
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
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
        print(f"Gemini API Error: {e}")
        return None

def generate_stock_bio(ticker, name):
    prompt = f"""
    Analyze the company '{name}' with stock ticker '{ticker}'.
    Create a plain-English, conversational profile suitable for a 14-year-old student (no finance jargon, engaging tone like Morning Brew).
    Provide the output in JSON format with these exact keys:
    "what_it_does": "Explain what this company actually does in 2-3 sentences.",
    "why_it_matters": "Explain why this company is important in the market/world in 2-3 sentences.",
    "how_it_makes_money": "Explain how they generate revenue (what do they sell, who pays them) in 2-3 sentences.",
    "metrics_context": "Explain how a student should interpret this stock's P/E ratio and Market Cap in 2-3 sentences in simple terms."
    """
    res = generate_json_from_gemini(prompt)
    if res:
        return res
    return {
        "what_it_does": f"This is {name} ({ticker}), a leading company in its industry.",
        "why_it_matters": "It plays a major role in global markets and consumer trends.",
        "how_it_makes_money": "It sells high-quality products and services to its customers.",
        "metrics_context": "When looking at its financial metrics, consider its price relative to earnings and overall size."
    }

def generate_dictionary_definition(term):
    prompt = f"""
    Explain the financial term '{term}' in plain-English for a 14-year-old.
    Use an engaging, friendly, and non-intimidating tone (like Duolingo/Notion style).
    Provide the output in JSON format with these exact keys:
    "definition_simplified": "A simple 1-2 sentence explanation using basic language.",
    "example_scenario": "A concrete, relatable real-world example (e.g. selling lemonade, buying shoes, pocket money) to illustrate the term in action."
    """
    res = generate_json_from_gemini(prompt)
    if res:
        return res
    return {
        "definition_simplified": f"A financial term related to how markets, businesses, or economies work.",
        "example_scenario": f"Think of when you buy or trade items with your friends."
    }

def generate_news_impact(headline):
    prompt = f"""
    Analyze this news headline: "{headline}"
    Map the cause-and-effect relationship for a high school student learning finance.
    Provide the output in JSON format with these exact keys:
    "cause_effect": "A short 2-3 sentence explanation of the cause and its downstream effect on businesses and consumers (e.g., 'If X happens, it makes raw materials costlier, which leads to Y...').",
    "sector_affected": "The name of the main sector affected (e.g., Tech, Energy, Retail, Automotive).",
    "suggested_stocks": "A list of 1 to 3 stock tickers of major companies affected by this news, as a list of strings, e.g. ['AAPL', 'TSLA']."
    """
    res = generate_json_from_gemini(prompt)
    if res:
        return res
    return {
        "cause_effect": "This news affects market conditions, which can alter consumer spending and company costs.",
        "sector_affected": "General Market",
        "suggested_stocks": []
    }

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
    if res:
        return res
    return {
        "title": f"The {concept} Challenge",
        "scenario_description": f"You are faced with a financial situation involving {concept}.",
        "option_a": "Take action immediately to buy/sell.",
        "option_b": "Wait and research the trends further.",
        "option_c": "Do nothing and keep your current assets.",
        "correct_option": "B",
        "ideal_reasoning": "Researching further allows you to make informed decisions rather than guessing based on emotion."
    }

def calibrate_student_reasoning(scenario, selected, correct, reasoning, ideal):
    prompt = f"""
    A student has answered a multiple choice challenge question.
    Scenario: {scenario}
    Student selected: {selected}
    Correct option: {correct}
    Student's reasoning: {reasoning}
    Ideal reasoning: {ideal}
    
    Evaluate whether the student's logic and reasoning are correct, not just whether their option matches.
    Provide the output in JSON format with these exact keys:
    "score": <An integer from 0 to 100 representing reasoning quality>,
    "feedback": "A short, encouraging 2-3 sentence explanation of what they got right and how they can improve their financial reasoning (addressed directly to the student)."
    """
    res = generate_json_from_gemini(prompt)
    if res:
        try:
            res["score"] = int(res.get("score", 0))
            return res
        except ValueError:
            pass
    # Fallback if API fails
    score = 100 if selected == correct else 0
    return {
        "score": score,
        "feedback": "Your answer option is registered. An admin will calibrate your reasoning soon."
    }
