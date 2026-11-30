def save_high_score(path, score):   
    """         
    (str, int) -> NoneType    0 if the file is missing or empty, otherwise the high score is
    saved to the file
    """
    try:
        with open(path, 'r') as file:
            high_score = int(file.read())
    except (FileNotFoundError, ValueError):
        high_score = 0

    if score > high_score:
        with open(path, 'w') as file:
            file.write(str(score))

def load_high_score(path):                # (str) -> int    0 if the file is missing or empty, otherwise the high score is returned
    try:
        with open(path, 'r') as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0
