import math

def calculate_probability(ability: float, difficulty: float) -> float:
    """
    Calculate the probability of a correct response using the 1PL Rasch Model.
    Since ability and difficulty are on a [0.1, 1.0] scale, we amplify the logit
    to make the probability curve steeper and more adaptive within this bounded range.
    """
    scaling_factor = 5.0 
    logit = scaling_factor * (ability - difficulty)
    
    # Avoid overflow
    if logit > 100:
        return 1.0
    if logit < -100:
        return 0.0
        
    prob = 1.0 / (1.0 + math.exp(-logit))
    return prob

def update_ability(current_ability: float, question_difficulty: float, is_correct: bool) -> float:
    """
    Update the user's ability score based on their answer.
    Uses a standard learning rate approach formula: Old + LR * (Actual - Expected).
    """
    prob_correct = calculate_probability(current_ability, question_difficulty)
    actual_score = 1.0 if is_correct else 0.0
    
    # Constant learning rate step size
    learning_rate = 0.2
    
    new_ability = current_ability + learning_rate * (actual_score - prob_correct)
    
    # Bound the ability score between 0.0 and 1.0
    new_ability = max(0.0, min(1.0, new_ability))
    
    return round(new_ability, 3)

def get_next_target_difficulty(current_ability: float) -> float:
    """
    Returns the target difficulty for the next question.
    In 1PL IRT, information is maximized when probability of success is ~0.5,
    which occurs when ability == difficulty.
    """
    return current_ability
