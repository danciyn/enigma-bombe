from enigma.constants import ALPHABET
from enigma.machine import EnigmaMachine
from bombe.crib import normalize_text
from bombe.propagation import solve_menu_constraints


def mapping_to_pairs(mapping):
    """
    Convert a reciprocal plugboard mapping into
    a list of letter pairs.

    Self-mapped letters are not included.
    """
    pairs = []
    visited = set()

    for a, b in mapping.items():
        if a in visited:
            continue

        if a not in ALPHABET or b not in ALPHABET:
            raise ValueError("Invalid plugboard letter")

        if mapping.get(b) != a:
            raise ValueError("Plugboard mapping is not reciprocal")

        if a != b:
            pairs.append("".join(sorted((a, b))))

        visited.add(a)
        visited.add(b)

    return sorted(pairs)


def verify_candidate(
    ciphertext,
    crib,
    candidate,
    max_plugboard_pairs=10,
):
    """
    Verify a Bombe candidate against the known crib.

    Unknown plugboard letters are treated as
    unconnected for this verification.

    Returns True only if the candidate's current
    plugboard assignment reproduces the crib.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    pairs = mapping_to_pairs(
        candidate["plugboard_mapping"]
    )

    if len(pairs) > max_plugboard_pairs:
        return False

    machine = EnigmaMachine(
        rotors=candidate["rotors"],
        positions=candidate["positions"],
        rings=candidate["rings"],
        reflector=candidate["reflector"],
        plugboard=" ".join(pairs),
    )

    encrypted = machine.encrypt(ciphertext)

    offset = candidate["crib_offset"]

    if offset < 0 or offset + len(crib) > len(encrypted):
        return False

    return encrypted[offset:offset + len(crib)] == crib



def classify_candidate(
    ciphertext,
    crib,
    candidate,
    max_plugboard_pairs=10,
):
    """
    Classify a Bombe candidate.

    Returns:
        "verified"   - current mapping reproduces the crib
        "incomplete" - current mapping does not reproduce
                       the crib, but has unassigned letters
        "invalid"    - definite constraint violation

    "Incomplete" does not guarantee that a valid
    plugboard completion exists.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    mapping = candidate["plugboard_mapping"]

    try:
        pairs = mapping_to_pairs(mapping)
    except ValueError:
        return "invalid"

    if len(pairs) > max_plugboard_pairs:
        return "invalid"

    offset = candidate["crib_offset"]

    if offset < 0 or offset + len(crib) > len(ciphertext):
        return "invalid"

    # A crib cannot have a letter encrypt to itself.
    for i, letter in enumerate(crib):
        if letter == ciphertext[offset + i]:
            return "invalid"

    # Check whether the current partial mapping
    # already reproduces the crib.
    if verify_candidate(
        ciphertext,
        crib,
        candidate,
        max_plugboard_pairs=max_plugboard_pairs,
    ):
        return "verified"

    # If every letter has an assigned mapping,
    # there is no room for additional connections.
    if len(mapping) == 26:
        return "invalid"

    return "incomplete"


def validate_partial_plugboard(mapping, max_pairs=10):
    """
    Check whether a partial plugboard mapping is valid.

    A valid mapping must:
    - Use only A-Z.
    - Be reciprocal.
    - Map each letter to exactly one letter.
    - Contain no more than max_pairs swaps.

    Self-mappings represent letters known to be unplugged.
    """
    if not isinstance(mapping, dict):
        return False

    if not isinstance(max_pairs, int) or max_pairs < 0 or max_pairs > 13:
        return False

    pair_count = 0

    for a, b in mapping.items():
        if a not in ALPHABET or b not in ALPHABET:
            return False

        if mapping.get(b) != a:
            return False

        if a != b and a < b:
            pair_count += 1

    return pair_count <= max_pairs


def complete_plugboard(
    partial_mapping,
    required_letters,
    max_pairs=10,
    max_solutions=100,
):
    """
    Generate reciprocal plugboard completions.

    Every required letter must receive a mapping.
    A required letter may connect to any unused
    letter A-Z, including letters outside the crib.

    Existing mappings are preserved.

    This is a bounded enumeration helper, not a
    complete Bombe constraint solver.
    """
    if not validate_partial_plugboard(
        partial_mapping, max_pairs
    ):
        return []

    required_letters = set(required_letters)

    if not required_letters.issubset(set(ALPHABET)):
        raise ValueError("Required letters must be A-Z")

    if max_solutions <= 0:
        return []

    solutions = []

    def backtrack(mapping):
        if len(solutions) >= max_solutions:
            return

        unresolved = sorted(
            letter for letter in required_letters
            if letter not in mapping
        )

        if not unresolved:
            solutions.append(mapping.copy())
            return

        letter = unresolved[0]

        # Option 1: letter is unplugged.
        new_mapping = mapping.copy()
        new_mapping[letter] = letter
        backtrack(new_mapping)

        # Option 2: connect to any unused letter,
        # even one outside required_letters.
        for partner in ALPHABET:
            if partner == letter or partner in mapping:
                continue

            new_mapping = mapping.copy()
            new_mapping[letter] = partner
            new_mapping[partner] = letter

            if validate_partial_plugboard(
                new_mapping, max_pairs
            ):
                backtrack(new_mapping)

    backtrack(partial_mapping.copy())
    return solutions


def find_valid_completions(
    ciphertext,
    crib,
    candidate,
    required_letters,
    max_pairs=10,
    max_solutions=100,
):
    """
    Find plugboard completions that reproduce the crib.

    Searches only assignments involving required_letters.
    Returns matching completion dictionaries.

    This is a bounded search, not an exhaustive
    satisfiability test over all 26 letters.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    completions = complete_plugboard(
        partial_mapping=candidate["plugboard_mapping"],
        required_letters=required_letters,
        max_pairs=max_pairs,
        max_solutions=max_solutions,
    )

    valid = []

    for mapping in completions:
        pairs = mapping_to_pairs(mapping)

        machine = EnigmaMachine(
            rotors=candidate["rotors"],
            positions=candidate["positions"],
            rings=candidate["rings"],
            reflector=candidate["reflector"],
            plugboard=" ".join(pairs),
        )

        decrypted = machine.encrypt(ciphertext)
        offset = candidate["crib_offset"]

        if decrypted[offset:offset + len(crib)] == crib:
            valid.append(mapping)

    return valid


def verify_menu_solutions(
    ciphertext,
    crib,
    candidate,
    menu,
    rotor_maps,
    max_pairs=10,
    max_solutions=100,
):
    """
    Solve the Bombe menu constraints and verify
    the resulting plugboard mappings against Enigma.

    Returns mappings that reproduce the crib.

    Search is bounded by max_solutions.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    solutions = solve_menu_constraints(
        menu=menu,
        rotor_maps=rotor_maps,
        initial_mapping=candidate["plugboard_mapping"],
        max_pairs=max_pairs,
        max_solutions=max_solutions,
    )

    verified = []

    for mapping in solutions:
        pairs = mapping_to_pairs(mapping)

        machine = EnigmaMachine(
            rotors=candidate["rotors"],
            positions=candidate["positions"],
            rings=candidate["rings"],
            reflector=candidate["reflector"],
            plugboard=" ".join(pairs),
        )

        decrypted = machine.encrypt(ciphertext)

        offset = candidate["crib_offset"]
        recovered = decrypted[
            offset:offset + len(crib)
        ]

        if recovered == crib:
            verified.append(mapping)

    return verified
