from enigma.constants import ALPHABET
from enigma.machine import EnigmaMachine
from bombe.crib import normalize_text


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