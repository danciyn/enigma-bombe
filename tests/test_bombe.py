# Test 1

import pytest

from bombe.crib import (
    normalize_text,
    find_crib_alignments,
    get_crib_pairs,
)


def test_normalize_text():
    assert normalize_text("Hello, World!") == "HELLOWORLD"


def test_valid_crib_alignments():
    offsets = find_crib_alignments("XYZABC", "ABC")
    assert offsets == [0, 1, 2]


def test_impossible_alignment():
    offsets = find_crib_alignments("HELLO", "HELLO")
    assert offsets == []


def test_crib_longer_than_ciphertext():
    assert find_crib_alignments("ABC", "HELLO") == []


def test_empty_crib():
    with pytest.raises(ValueError):
        find_crib_alignments("ABCDEF", "")


def test_get_crib_pairs():
    pairs = get_crib_pairs("XYZABC", "ABC", 0)

    assert pairs == [
        ("A", "X"),
        ("B", "Y"),
        ("C", "Z"),
    ]


def test_invalid_crib_offset():
    with pytest.raises(ValueError):
        get_crib_pairs("ABCDEF", "HELLO", 3)


# Test 2

from bombe.menu import (
    build_menu,
    get_menu_components,
    get_menu_cycles,
    get_menu_summary,
)


def test_build_menu():
    menu = build_menu("XYZ", "ABC", 0)

    assert menu.number_of_nodes() == 6
    assert menu.number_of_edges() == 3

    assert menu.has_edge("A", "X")
    assert menu.has_edge("B", "Y")
    assert menu.has_edge("C", "Z")


def test_menu_edge_positions():
    menu = build_menu("XYZABC", "ABC", 0)

    edge = menu.get_edge_data("A", "X")

    assert any(
        data["position"] == 0
        for data in edge.values()
    )


def test_menu_with_offset():
    menu = build_menu("XYZABC", "ABC", 1)

    positions = sorted(
        data["position"]
        for _, _, data in menu.edges(data=True)
    )

    assert positions == [1, 2, 3]


def test_menu_rejects_self_encryption():
    with pytest.raises(ValueError):
        build_menu("ABC", "ABC", 0)


def test_menu_components():
    menu = build_menu("XYZ", "ABC", 0)

    components = get_menu_components(menu)

    assert len(components) == 3


def test_menu_summary():
    menu = build_menu("XYZ", "ABC", 0)

    summary = get_menu_summary(menu)

    assert summary == {
        "nodes": 6,
        "edges": 3,
        "components": 3,
        "cycles": 0,
    }


def test_menu_preserves_parallel_edges():
    menu = build_menu("DZD", "ABA", 0)

    assert menu.number_of_edges("A", "D") == 2


def test_menu_detects_cycle():
    # A-B, B-C, C-A form a triangle.
    menu = build_menu("BCA", "ABC", 0)

    cycles = get_menu_cycles(menu)

    assert len(cycles) == 1
    assert set(cycles[0]) == {"A", "B", "C"}


# Test 3

from enigma.constants import ALPHABET
from bombe.propagation import (
    add_mapping,
    propagate_constraints,
)


def test_add_mapping():
    mapping = {}

    assert add_mapping(mapping, "A", "G")
    assert mapping["A"] == "G"
    assert mapping["G"] == "A"


def test_mapping_conflict():
    mapping = {}

    assert add_mapping(mapping, "A", "G")
    assert not add_mapping(mapping, "A", "H")


def test_mapping_self_connection():
    mapping = {}

    assert add_mapping(mapping, "A", "A")
    assert mapping["A"] == "A"


def test_propagation_with_identity_rotor():
    menu = build_menu("B", "A", 0)

    rotor_maps = {
        0: ALPHABET
    }

    result = propagate_constraints(
        menu,
        rotor_maps,
        start_letter="A",
        guess="A"
    )

    # Identity rotor mapping cannot satisfy
    # an A-B menu edge with a reciprocal plugboard.
    assert result is None


def test_propagation_detects_conflict():
    menu = build_menu("BC", "AA", 0)

    rotor_maps = {
        0: ALPHABET,
        1: ALPHABET,
    }

    result = propagate_constraints(
        menu,
        rotor_maps,
        start_letter="A",
        guess="A"
    )

    assert result is None


# Test 4

def test_propagation_successful_inference():
    # Menu relationship: A -- B
    menu = build_menu("B", "A", 0)

    # Artificial reciprocal rotor transformation:
    # A <-> B, all other letters unchanged.
    rotor_map = list(ALPHABET)
    rotor_map[0] = "B"
    rotor_map[1] = "A"

    rotor_maps = {
        0: "".join(rotor_map)
    }

    result = propagate_constraints(
        menu,
        rotor_maps,
        start_letter="A",
        guess="A"
    )

    assert result is not None
    assert result["A"] == "A"
    assert result["B"] == "B"


# Test 5

from enigma.machine import EnigmaMachine
from bombe.search import generate_rotor_maps

def test_generate_rotor_maps_length():
    maps = generate_rotor_maps(message_length=5)

    assert len(maps) == 5
    assert set(maps.keys()) == {0, 1, 2, 3, 4}


def test_rotor_maps_are_permutations():
    maps = generate_rotor_maps(message_length=10)

    for transformation in maps.values():
        assert len(transformation) == 26
        assert set(transformation) == set(ALPHABET)


def test_rotor_maps_are_reciprocal():
    maps = generate_rotor_maps(message_length=10)

    for transformation in maps.values():
        for i, letter in enumerate(ALPHABET):
            output_index = ALPHABET.index(transformation[i])

            assert transformation[output_index] == letter
            assert transformation[i] != letter


def test_rotor_maps_match_enigma():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard=""
    )

    maps = generate_rotor_maps(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        message_length=5
    )

    expected = machine.encrypt("AAAAA")

    actual = "".join(
        maps[i][0]
        for i in range(5)
    )

    assert actual == expected == "BDZGO"


def test_rotor_maps_change_with_position():
    maps = generate_rotor_maps(message_length=3)

    assert maps[0] != maps[1]
    assert maps[1] != maps[2]


def test_zero_length_rotor_maps():
    assert generate_rotor_maps(message_length=0) == {}


# Test 6

from bombe.search import search_bombe

def test_bombe_search_finds_known_position():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard=""
    )

    plaintext = "HELLOWORLD"
    ciphertext = machine.encrypt(plaintext)

    results = search_bombe(
        ciphertext=ciphertext,
        crib=plaintext,
        rotors=("I", "II", "III"),
        rings="AAA",
        candidate_positions=["AAA", "AAB", "AAC"],
    )

    assert any(
        result["positions"] == "AAA"
        and result["crib_offset"] == 0
        for result in results
    )


# Test 7

from bombe.verify import mapping_to_pairs, verify_candidate


def test_mapping_to_pairs():
    mapping = {
        "A": "V",
        "V": "A",
        "B": "S",
        "S": "B",
        "C": "C",
    }

    assert mapping_to_pairs(mapping) == ["AV", "BS"]


def test_verify_known_candidate():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard="",
    )

    plaintext = "HELLOWORLD"
    ciphertext = machine.encrypt(plaintext)

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    assert verify_candidate(
        ciphertext, plaintext, candidate
    )


def test_verify_rejects_wrong_position():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard="",
    )

    plaintext = "HELLOWORLD"
    ciphertext = machine.encrypt(plaintext)

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAB",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    assert not verify_candidate(
        ciphertext, plaintext, candidate
    )


def test_mapping_rejects_nonreciprocal():
    import pytest

    with pytest.raises(ValueError):
        mapping_to_pairs({"A": "B"})
