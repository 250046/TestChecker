import re
import random
import string

def validate_name(full_name: str) -> tuple[bool, str | None]:
    """
    Validate Uzbek full name.
    Returns (is_valid, gender) where gender is 'male' or 'female'
    """
    parts = full_name.strip().split()
    
    if len(parts) != 2:
        return False, None
    
    first_name, last_name = parts
    
    # Check for numbers or special symbols
    if not re.match(r'^[a-zA-Z\']+$', first_name) or not re.match(r'^[a-zA-Z\']+$', last_name):
        return False, None
    
    last_name_lower = last_name.lower()
    
    # Check ending: 'va' for female, 'v' for male
    if last_name_lower.endswith('va'):
        return True, 'female'
    elif last_name_lower.endswith('v'):
        return True, 'male'
    
    return False, None

def generate_test_code(length: int = 6) -> str:
    """Generate a random test code"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def parse_test_submission(text: str) -> tuple[str, list] | None:
    """
    Parse test submission in format: testkodi*a,b,c,d,-1,2,1/2,1.2
    Returns (test_code, answers) or None if invalid
    """
    if '*' not in text:
        return None
    
    parts = text.split('*', 1)
    if len(parts) != 2:
        return None
    
    test_code = parts[0].strip().lower()
    answers_str = parts[1].strip()
    
    if not test_code or not answers_str:
        return None
    
    answers = [a.strip().lower() for a in answers_str.split(',')]
    return test_code, answers

def parse_test_creation(text: str) -> tuple[str, list] | None:
    """
    Parse test creation in format: Test nomi+a,b,c,d,a,c,b
    Returns (test_name, correct_answers) or None if invalid
    """
    if '+' not in text:
        return None
    
    parts = text.split('+', 1)
    if len(parts) != 2:
        return None
    
    test_name = parts[0].strip()
    answers_str = parts[1].strip()
    
    if not test_name or not answers_str:
        return None
    
    answers = [a.strip().lower() for a in answers_str.split(',')]
    return test_name, answers

def parse_points(text: str) -> list[int] | None:
    """
    Parse points in format: 5,5,5,5,5
    Returns list of integers or None if invalid
    """
    try:
        points = [int(p.strip()) for p in text.split(',')]
        return points
    except ValueError:
        return None

def calculate_score(user_answers: list, correct_answers: list, points: list) -> int:
    """Calculate score based on answers and points"""
    score = 0
    for i, (user_ans, correct_ans) in enumerate(zip(user_answers, correct_answers)):
        if user_ans == correct_ans.lower():
            if i < len(points):
                score += points[i]
    return score

def get_result_message(score: int, full_name: str) -> str:
    """Get result feedback message based on score"""
    if score >= 800:
        return f"🎉 Juda zo'r natija, <b>{full_name}</b>!\n\n✨ Imtihonda ham shu natijaga erishish nasib qilsin."
    elif score >= 750:
        return "👍 Yaxshi natija!\n\n📚 Mayda xatolar bor ekan. Ustingizda ozroq ishlang."
    else:
        return "💪 Harakat qiling!\n\n📚 Kamchiliklaringiz ko'p ekan.\nUstingizda ko'proq ishlang yoki Mr Qilichbek kurslariga qo'shiling."
