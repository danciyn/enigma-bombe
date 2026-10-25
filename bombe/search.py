from enigma.constants import ALPHABET
from enigma.machine import EnigmaMachine
from bombe.crib import find_crib_alignments
from bombe.menu import build_menu
from bombe.propagation import propagate_constraints
from bombe.propagation import validate_mapping
from bombe.verify import mapping_to_pairs


def generate_rotor_maps(
    rotors=("I", "II", "III"),
    positions="AAA",
    rings="AAA",
    reflector="B",
    message_length=1,
):
    """
    Generate Enigma rotor transformations for each
    message position, excluding the plugboard.

    Returns:
        {
            0: "26-character permutation",
            1: "26-character permutation",
            ...
        }

    Each transformation accounts for rotor stepping
    before encrypting its character.
    """
    if message_length < 0:
        raise ValueError("Message length cannot be negative")

    machine = EnigmaMachine(
        rotors=rotors,
        positions=positions,
        rings=rings,
        reflector=reflector,
        plugboard="",
    )

    rotor_maps = {}

    for position in range(message_length):
        # Advance rotors once for this message character.
        machine.step_rotors()

        transformation = []

        for letter in ALPHABET:
            index = ALPHABET.index(letter)

            # Forward: right -> middle -> left.
            for rotor in reversed(machine.rotors):
                index = rotor.forward(index)

            # Reflector.
            index = machine.reflector.reflect(index)

            # Backward: left -> middle -> right.
            for rotor in machine.rotors:
                index = rotor.backward(index)

            transformation.append(ALPHABET[index])

        rotor_maps[position] = "".join(transformation)

    return rotor_maps



def search_bombe(
    ciphertext,
    crib,
    rotors=("I", "II", "III"),
    rings="AAA",
    reflector="B",
    candidate_positions=None,
):
    """
    Search Enigma starting positions using crib menus.

    Returns partial plugboard candidates that survive
    constraint propagation.
    """
    ciphertext = "".join(
        c for c in ciphertext.upper() if c in ALPHABET
    )

    offsets = find_crib_alignments(ciphertext, crib)

    # Build menus once, outside the rotor search.
    menus = [
        (offset, build_menu(ciphertext, crib, offset))
        for offset in offsets
    ]

    if candidate_positions is None:
        candidate_positions = (
            a + b + c
            for a in ALPHABET
            for b in ALPHABET
            for c in ALPHABET
        )

    results = []

    for positions in candidate_positions:
        if not menus:
            break

        # Generate maps up to the last position needed.
        last_position = max(
            data["position"]
            for _, menu in menus
            for _, _, data in menu.edges(data=True)
        )

        rotor_maps = generate_rotor_maps(
            rotors=rotors,
            positions=positions,
            rings=rings,
            reflector=reflector,
            message_length=last_position + 1,
        )

        for offset, menu in menus:
            start_letter = next(iter(menu.nodes))

            for guess in ALPHABET:
                mapping = propagate_constraints(
                    menu,
                    rotor_maps,
                    start_letter,
                    guess,
                )

                if mapping is None:
                    continue

                # Reject mappings that violate menu constraints.
                if not validate_mapping(menu, rotor_maps, mapping):
                    continue

                # Enforce the maximum number of plugboard pairs.
                pairs = mapping_to_pairs(mapping)

                if len(pairs) > 10:
                    continue

                results.append({
                    "rotors": rotors,
                    "positions": positions,
                    "rings": rings,
                    "reflector": reflector,
                    "crib_offset": offset,
                    "plugboard_mapping": mapping,
                })


    return results