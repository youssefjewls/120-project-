# ------------------------------------------
# Atom Catcher - CHE120 Final Project
# University of Waterloo, Ontario
#
# Group members:
#   - Emerson Eliuk (EE)
#   - Kiera Yoon (KY)
#   - Umar Rawther (UR)
#   - Youssef Elgendy (YE)
#
# chemistry.py | element, molecule and level data, and the formula display functions.
# Written by: Kiera Yoon (KY)
# ------------------------------------------

SUBSCRIPTS = { # Dictionary that pairs normal digits with subscript digits for formatting chemical formulas
    "0": "₀",
    "1": "₁",
    "2": "₂",
    "3": "₃",
    "4": "₄",
    "5": "₅",
    "6": "₆",
    "7": "₇",
    "8": "₈",
    "9": "₉",
}

ELEMENTS = { # Dictionary that contains information about each element used in the game
    "H": { # Dictionary that contains information about specfic element
        "name": "Hydrogen", # Name of the element
        "number": 1, # Atomic number for the element
        "mass": 1.008, # Molar mass in g/mol for the element
        "colour": (240, 240, 240), # RGB colour for element in the game
        "source": "IUPAC Standard Atomic Weights", # Where the formula, mass, and colour information comes from
    },
    "C": {
        "name": "Carbon",
        "number": 6,
        "mass": 12.011,
        "colour": (65, 65, 65), 
        "source": "IUPAC Standard Atomic Weights",
    },
    "N": {
        "name": "Nitrogen",
        "number": 7,
        "mass": 14.007,
        "colour": (50, 100, 230),
        "source": "IUPAC Standard Atomic Weights",
    },
    "O": {
        "name": "Oxygen",
        "number": 8,
        "mass": 15.999,
        "colour": (220, 40, 40),
        "source": "IUPAC Standard Atomic Weights",
    },
    "He": {
        "name": "Helium",
        "number": 2,
        "mass": 4.003,
        "colour": (175, 110, 235),
        "source": "IUPAC Standard Atomic Weights",
    },
    "Ne": {
        "name": "Neon",
        "number": 10,
        "mass": 20.180,
        "colour": (175, 110, 235),
        "source": "IUPAC Standard Atomic Weights",
    },
    "Ar": {
        "name": "Argon",
        "number": 18,
        "mass": 39.948,
        "colour": (175, 110, 235),
        "source": "IUPAC Standard Atomic Weights",
    },
}

MOLECULES = { # Dictionary that contains information about each molecule used in the game
    "H2O": { # Dictionary that contains information about the specific molecule
        "name": "Water", # Name of the molecule
        "atoms": {"H": 2, "O": 1}, # Dictionary that contains the number of each atom in the molecule
        "shape": "bent", # The shape of the molecule
        "fact": "Every drop has two hydrogen atoms for each oxygen atom.", # A fun fact about the molecule
        "source": "NIST Chemistry WebBook / IUPAC", # Where the formula, mass, and shape information comes from
    },
    "O2": {
        "name": "Oxygen gas",
        "atoms": {"O": 2},
        "shape": "linear",
        "fact": "Two oxygen atoms joined together make the gas we breathe in.",
        "source": "IUPAC",
    },
    "N2": {
        "name": "Nitrogen gas",
        "atoms": {"N": 2},
        "shape": "linear",
        "fact": "Nitrogen gas makes up about 78% of Earth's air.",
        "source": "IUPAC",
    },
    "CO2": {
        "name": "Carbon dioxide",
        "atoms": {"C": 1, "O": 2},
        "shape": "linear",
        "fact": "We breathe carbon dioxide out, and plants use it to grow.",
        "source": "NIST Chemistry WebBook / IUPAC",
    },
    "CH4": {
        "name": "Methane",
        "atoms": {"C": 1, "H": 4},
        "shape": "tetrahedral",
        "fact": "Methane is the main part of natural gas used in many stoves.",
        "source": "NIST Chemistry WebBook / IUPAC",
    },
    "NH3": {
        "name": "Ammonia",
        "atoms": {"N": 1, "H": 3},
        "shape": "trigonal pyramidal",
        "fact": "Ammonia is found in many household glass and surface cleaners.",
        "source": "NIST Chemistry WebBook / IUPAC",
    },
    "H2O2": {
        "name": "Hydrogen peroxide",
        "atoms": {"H": 2, "O": 2},
        "shape": "non-planar",
        "fact": "Dilute hydrogen peroxide is a common antiseptic in first-aid kits.",
        "source": "NIST Chemistry WebBook / PubChem",
    },
}

LEVELS = [ # List of dictionaries that contains information about each level in the game
    {
        "theme": "Water", # Theme of the level
        "molecules": ["H2O", "H2O", "H2O"], # List of molecules that the user needs to catch in the level
        "end_text": ( # Text that is displayed at the end of the level
            "Every drop of water has two hydrogen atoms for each oxygen atom. "
            "This slow first level is a warm-up so you can get the hang of catching."
        ),
        "source": "NIST Chemistry WebBook / IUPAC", # Where the formula, mass, and shape information comes from
    },
    {
        "theme": "The air we breathe",
        "molecules": ["O2", "N2", "CO2"],
        "end_text": (
            "About 78% of the air around us is nitrogen (N₂), not oxygen (O₂), "
            "with a smaller share of carbon dioxide (CO₂)."
        ),
        "source": "IUPAC",
    },
    {
        "theme": "The kitchen",
        "molecules": ["CH4", "H2O", "CO2"],
        "end_text": (
            "Lighting a gas stove burns methane (CH₄) with oxygen to make "
            "carbon dioxide (CO₂) and water (H₂O): CH₄ + 2 O₂ -> CO₂ + 2 H₂O."
        ),
        "source": "NIST Chemistry WebBook / IUPAC",
    },
    {
        "theme": "Under the sink",
        "molecules": ["NH3", "H2O2", "H2O"],
        "end_text": (
            "Ammonia (NH₃) shows up in many glass cleaners, while dilute "
            "hydrogen peroxide (H₂O₂) is common in first-aid kits."
        ),
        "source": "NIST Chemistry WebBook / PubChem",
    },
    {
        "theme": "Mix it up",
        "molecules": ["H2O", "CO2", "CH4", "NH3", "H2O2"],
        "end_text": (
            "Nice work! Atoms fall faster from here on, and special drops appear "
            "twice as often."
        ),
        "source": "Atom Catcher design plan",
    },
    {
        "theme": "Endless mode",
        "molecules": ["H2O", "O2", "N2", "CO2", "CH4", "NH3", "H2O2"],
        "end_text": (
            "Endless mode keeps speeding up until you run out of lives—see how "
            "high your score can go!"
        ),
        "source": "Atom Catcher design plan",
    },
]

SPECIAL_DROP_MESSAGES = { # Dictionary that contains messages for special drops in the game
    "noble": "Noble gas! It doesn't bond with anything, so it's harmless.",
    "radical": "Free radical! It's so reactive that it breaks off part of your molecule.",
    "catalyst": "Catalyst! It makes reactions easier, so the atoms you need come to you.",
}


def format_formula(formula): # Takes the plain formula without any subscripts and converst to a formula with subscript digits
    """(str) -> str
    Return formula with ASCII digits converted into Unicode subscript digits.

    >>> format_formula('H2O')
    'H₂O'
    >>> format_formula('CH4')
    'CH₄'
    >>> format_formula('O2')
    'O₂'
    """
    # Written by: Kiera
    result = "" # Creates empty string to build new formula
    for ch in formula: # Iterates through each character in the formula one at a time
        if ch in SUBSCRIPTS: # Checks if the current character is a digit that has a subscript equivalent
            result = result + SUBSCRIPTS[ch] # If it is, adds the subscript equivalent to the result string
        else: # If the current character is not a digit that has a subscript equivalent
            result = result + ch
    return result # Returns the new formula with subscript digits


def molar_mass(atoms): # Takes a dictionary of atoms and their counts and returns the total molar mass of the molecule
    """(dict) -> float
    Return the molar mass in g/mol for a molecule's atom-count dictionary,
    rounded to 3 decimal places.

    >>> molar_mass({'H': 2, 'O': 1})
    18.015
    >>> molar_mass({'C': 1, 'H': 4})
    16.043
    """
    # Written by: Kiera
    total = 0.0 # Initializes a variable to hold the total molar mass
    for symbol, count in atoms.items(): # Iterates through each atom in the dictionary, where symbol is the atom's symbol and count is the number of atoms
        total = total + ELEMENTS[symbol]["mass"] * count # Adds the molar mass of the current atom multiplied by its count to the total
    return round(total, 3) # Returns the total molar mass rounded to 3 decimal places


def fact_card_lines(formula): # Takes a formula and returns a list of strings that contain the information for the fact card of the molecule
    """(str) -> list of str
    Return formatted lines of text for the fact card of the given formula.

    >>> fact_card_lines('NH3')[0]
    'NH₃ — Ammonia'
    >>> '17.031 g/mol' in fact_card_lines('NH3')[1]
    True
    """
    # Written by: Kiera
    mol = MOLECULES[formula] # Looks up the molecule in the MOLECULES dictionary using the formula as the key
    pretty_formula = format_formula(formula) # Converts the formula to a pretty format with subscript digits
    mass = molar_mass(mol["atoms"]) # Calculates the molar mass of the molecule using its atom-count dictionary
    header = f"{pretty_formula} — {mol['name']}" # Creates a header string that contains the pretty formula and the name of the molecule
    mass_and_shape = f"Molar mass: {mass:.3f} g/mol  |  Shape: {mol['shape']}" # Creates a string that contains the molar mass and shape of the molecule
    fact_line = mol["fact"] # Retrieves the fun fact about the molecule from the MOLECULES dictionary
    return [header, mass_and_shape, fact_line] # Returns a list of strings that contain the header, mass and shape, and fun fact about the molecule