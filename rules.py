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
# rules.py | the catch rules: is_atom_needed, add_atom, is_molecule_complete, atoms_remaining.
# Written by: Emerson Eliuk (EE)
# ------------------------------------------

def is_atom_needed(target, collected, symbol):
    """ (dict, dict, str) -> bool
    Return True iff symbol is in target and fewer of it have been collected
    than target requires.
    >>> is_atom_needed({'H': 2, 'O': 1}, {'H': 2}, 'H')
    False
    >>> is_atom_needed({'H': 2, 'O': 1}, {'H': 1}, 'H')
    True
    """
    return symbol in target and collected .get(symbol, 0) < target[symbol]

def add_atom(collected, symbol):
    """ (dict, str) -> NoneType
    Add one atom of symbol to collected.
    >>> collected = {'H': 1}
    >>> add_atom(collected, 'H')
    >>> collected
    {'H': 2}
    """
    collected[symbol] = collected.get(symbol, 0) + 1

def is_molecule_complete(target, collected):   # (dict, dict) -> bool
    """ Return True iff collected contains at least as many of each atom as
    target requires.
    >>> is_molecule_complete({'H': 2, 'O': 1}, {'H': 2, 'O': 1})
    True
    >>> is_molecule_complete({'H': 2, 'O': 1}, {'H': 2})
    False
    """
    for symbol in target:
        if collected.get(symbol, 0) < target[symbol]:
            return False
    return True

def atoms_remaining(target, collected):    # (dict, dict) -> dict
    """ Return a dictionary containing the number of each atom still needed to
    complete the molecule.
    >>> atoms_remaining({'H': 2, 'O': 1}, {'H': 1})
    {'H': 1, 'O': 1}
    >>> atoms_remaining({'H': 2, 'O': 1}, {'H': 2, 'O': 1})
    {}
    """
    remaining = {}
    for symbol in target:
        if collected.get(symbol, 0) < target[symbol]:
            remaining[symbol] = target[symbol] - collected.get(symbol, 0)
    return remaining

def parse_formula(formula):               # (str) -> dict   e.g. 'CH4' -> {'C': 1, 'H': 4}
    """ Return a dictionary containing the number of each atom in formula.
    >>> parse_formula('CH4')
    {'C': 1, 'H': 4}
    >>> parse_formula('H2O')
    {'H': 2, 'O': 1}
    """
    import re
    pattern = r'([A-Z][a-z]?)(\d*)'
    matches = re.findall(pattern, formula)
    atom_counts = {}
    for symbol, count in matches:
        atom_counts[symbol] = atom_counts.get(symbol, 0) + (int(count) if count else 1)
    return atom_counts


