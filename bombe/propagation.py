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