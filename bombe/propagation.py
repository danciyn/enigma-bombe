from collections import deque

from enigma.constants import ALPHABET


def add_mapping(mapping, a, b):
    """Add a reciprocal plugboard mapping."""
    if a not in ALPHABET or b not in ALPHABET:
        raise ValueError("Mapping letters must be A-Z")

    if a in mapping and mapping[a] != b:
        return False

    if b in mapping and mapping[b] != a:
        return False

    mapping[a] = b
    mapping[b] = a
    return True



def propagate_constraints(menu, rotor_maps, start_letter, guess):
    """
    Propagate reciprocal plugboard constraints.

    Returns a mapping dictionary, or None if
    any constraint is inconsistent.
    """
    mapping = {}

    if not add_mapping(mapping, start_letter, guess):
        return None

    changed = True

    while changed:
        changed = False

        for a, b, data in menu.edges(data=True):
            position = data["position"]
            rotor_map = rotor_maps[position]

            # Constraint in the forward direction:
            # S(b) = E(S(a))
            if a in mapping:
                inferred = rotor_map[
                    ALPHABET.index(mapping[a])
                ]

                if b in mapping:
                    if mapping[b] != inferred:
                        return None
                else:
                    if not add_mapping(mapping, b, inferred):
                        return None
                    changed = True

            # Constraint in the reverse direction:
            # S(a) = E(S(b))
            if b in mapping:
                inferred = rotor_map[
                    ALPHABET.index(mapping[b])
                ]

                if a in mapping:
                    if mapping[a] != inferred:
                        return None
                else:
                    if not add_mapping(mapping, a, inferred):
                        return None
                    changed = True

    return mapping



def validate_mapping(menu, rotor_maps, mapping):
    """
    Check whether a partial plugboard mapping
    satisfies every fully assigned menu constraint.
    """
    for a, b, data in menu.edges(data=True):
        if a not in mapping or b not in mapping:
            continue

        rotor_map = rotor_maps[data["position"]]

        expected_b = rotor_map[
            ALPHABET.index(mapping[a])
        ]

        expected_a = rotor_map[
            ALPHABET.index(mapping[b])
        ]

        if mapping[b] != expected_b:
            return False

        if mapping[a] != expected_a:
            return False

    return True


def extend_mapping_with_constraints(
    menu,
    rotor_maps,
    initial_mapping,
    start_letter,
    guess,
    max_pairs=10,
):
    """
    Extend an existing plugboard mapping using
    a new guess and the Bombe menu constraints.

    Returns an updated reciprocal mapping, or
    None if a contradiction is detected.
    """
    mapping = initial_mapping.copy()

    if not add_mapping(mapping, start_letter, guess):
        return None

    changed = True

    while changed:
        changed = False

        for a, b, data in menu.edges(data=True):
            rotor_map = rotor_maps[data["position"]]

            for source, target in ((a, b), (b, a)):
                if source not in mapping:
                    continue

                inferred = rotor_map[
                    ALPHABET.index(mapping[source])
                ]

                if target in mapping:
                    if mapping[target] != inferred:
                        return None
                else:
                    if not add_mapping(
                        mapping, target, inferred
                    ):
                        return None

                    changed = True

        # Count completed plugboard swaps.
        pair_count = sum(
            1
            for a, b in mapping.items()
            if a != b and a < b
        )

        if pair_count > max_pairs:
            return None

    return mapping


def solve_menu_constraints(
    menu,
    rotor_maps,
    initial_mapping=None,
    max_pairs=10,
    max_solutions=100,
):
    """
    Find reciprocal plugboard mappings consistent
    with all Bombe menu constraints.

    Assigns every menu letter, allowing connections
    to any unused letter in the alphabet.

    Returns up to max_solutions solutions.
    """
    if initial_mapping is None:
        initial_mapping = {}

    if max_solutions <= 0:
        return []

    alphabet_set = set(ALPHABET)

    # Check the initial mapping.
    for a, b in initial_mapping.items():
        if a not in alphabet_set or b not in alphabet_set:
            return []
        if initial_mapping.get(b) != a:
            return []

    solutions = []
    menu_letters = set(menu.nodes())

    def count_pairs(mapping):
        return sum(
            1
            for a, b in mapping.items()
            if a != b and a < b
        )

    def backtrack(mapping):
        if len(solutions) >= max_solutions:
            return

        if count_pairs(mapping) > max_pairs:
            return

        unresolved = sorted(
            letter for letter in menu_letters
            if letter not in mapping
        )

        if not unresolved:
            solutions.append(mapping.copy())
            return

        letter = unresolved[0]

        # Try leaving the letter unplugged first,
        # then try every other available partner.
        for partner in ALPHABET:
            if partner != letter and partner in mapping:
                continue

            extended = extend_mapping_with_constraints(
                menu=menu,
                rotor_maps=rotor_maps,
                initial_mapping=mapping,
                start_letter=letter,
                guess=partner,
                max_pairs=max_pairs,
            )

            if extended is not None:
                backtrack(extended)

    backtrack(initial_mapping.copy())
    return solutions
