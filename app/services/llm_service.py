import os
from anthropic import AsyncAnthropic
from app.db.models import UserSessionModel

async def generate_study_plan(session: UserSessionModel) -> str:
    """
    Generates a personalized 3-step study plan based on user session history using Anthropic's Claude.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_anthropic_api_key_here":
        return "Anthropic API key not configured. Mock 3-step plan:\n1. Review your missed topics.\n2. Practice easier problems.\n3. Take another diagnostic test."
    
    client = AsyncAnthropic(api_key=api_key)
    
    # Analyze history
    correct = []
    incorrect = []
    
    for r in session.history:
        if r.is_correct:
            correct.append(f"- Topic: {r.topic}, Difficulty: {r.difficulty}")
        else:
            incorrect.append(f"- Topic: {r.topic}, Difficulty: {r.difficulty}")
            
    prompt = f"""
    The student just finished an adaptive diagnostic test.
    They answered {session.questions_answered} questions.
    Final estimated ability score (0.0 to 1.0): {session.ability_score}
    
    Questions answered incorrectly:
    {chr(10).join(incorrect) if incorrect else "None"}
    
    Questions answered correctly:
    {chr(10).join(correct) if correct else "None"}
    
    Based on this performance, provide a concise, personalized 3-step study plan targeting their specific weaknesses. Be encouraging and specific. Do NOT return markdown headers, just the 3 numbered steps.
    """
    
    try:
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=300,
            system="You are an expert tutor analyzing student performance data and providing precise study plans.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text.strip()
    except Exception as e:
        return f"Could not generate study plan due to an error: {str(e)}"
