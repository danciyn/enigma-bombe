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


# Test 8

from bombe.verify import classify_candidate


def test_classify_verified_candidate():
    machine = EnigmaMachine(positions="AAA")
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

    assert classify_candidate(
        ciphertext, plaintext, candidate
    ) == "verified"


def test_classify_invalid_self_encryption():
    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    assert classify_candidate(
        "HELLO", "HELLO", candidate
    ) == "invalid"


def test_classify_incomplete_candidate():
    machine = EnigmaMachine(positions="AAA")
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

    assert classify_candidate(
        ciphertext, plaintext, candidate
    ) == "incomplete"


# Test 9

from bombe.propagation import validate_mapping


def test_validate_consistent_mapping():
    menu = build_menu("B", "A", 0)

    rotor_map = list(ALPHABET)
    rotor_map[0] = "B"
    rotor_map[1] = "A"

    maps = {0: "".join(rotor_map)}

    mapping = {"A": "A", "B": "B"}

    assert validate_mapping(menu, maps, mapping)


def test_validate_inconsistent_mapping():
    menu = build_menu("B", "A", 0)

    maps = {0: ALPHABET}

    mapping = {"A": "A", "B": "B"}

    assert not validate_mapping(menu, maps, mapping)


def test_search_still_finds_known_position():
    machine = EnigmaMachine(positions="AAA")

    plaintext = "HELLOWORLD"
    ciphertext = machine.encrypt(plaintext)

    candidates = search_bombe(
        ciphertext,
        plaintext,
        candidate_positions=["AAA", "AAB", "AAC"],
    )

    assert any(
        candidate["positions"] == "AAA"
        for candidate in candidates
    )


# Test 10

def test_search_candidates_respect_plugboard_limit():
    machine = EnigmaMachine(positions="AAA")

    plaintext = "HELLOWORLD"
    ciphertext = machine.encrypt(plaintext)

    candidates = search_bombe(
        ciphertext,
        plaintext,
        candidate_positions=["AAA", "AAB", "AAC"],
    )

    for candidate in candidates:
        pairs = mapping_to_pairs(
            candidate["plugboard_mapping"]
        )

        assert len(pairs) <= 10


# Test 11

def test_bombe_search_with_real_plugboard():
    plaintext = "WEATHERREPORT"

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        plugboard="AV BS CG DL FU",
    )

    ciphertext = machine.encrypt(plaintext)

    candidates = search_bombe(
        ciphertext=ciphertext,
        crib=plaintext,
        rotors=("I", "II", "III"),
        rings="AAA",
        reflector="B",
        candidate_positions=["AAA", "AAB", "AAC"],
    )

    original_position_candidates = [
        candidate
        for candidate in candidates
        if candidate["positions"] == "AAA"
        and candidate["crib_offset"] == 0
    ]

    assert len(original_position_candidates) > 0


# Test 12

from bombe.verify import validate_partial_plugboard


def test_valid_partial_plugboard():
    mapping = {
        "A": "V",
        "V": "A",
        "B": "S",
        "S": "B",
        "C": "C",
    }

    assert validate_partial_plugboard(mapping)


def test_invalid_nonreciprocal_plugboard():
    mapping = {
        "A": "V",
        "V": "B",
    }

    assert not validate_partial_plugboard(mapping)


def test_invalid_plugboard_pair_limit():
    mapping = {}

    pairs = [
        "AB", "CD", "EF", "GH", "IJ",
        "KL", "MN", "OP", "QR", "ST", "UV"
    ]

    for pair in pairs:
        a, b = pair
        mapping[a] = b
        mapping[b] = a

    assert not validate_partial_plugboard(mapping)


def test_valid_self_mappings():
    mapping = {
        "A": "A",
        "B": "B",
        "C": "C",
    }

    assert validate_partial_plugboard(mapping)


# Test 13

from bombe.verify import complete_plugboard


def test_complete_plugboard_self_mappings():
    solutions = complete_plugboard(
        partial_mapping={},
        required_letters="AB",
    )

    assert {"A": "A", "B": "B"} in solutions


def test_complete_plugboard_pair():
    solutions = complete_plugboard(
        partial_mapping={},
        required_letters="AB",
    )

    assert {"A": "B", "B": "A"} in solutions


def test_complete_plugboard_preserves_existing():
    solutions = complete_plugboard(
        partial_mapping={"A": "V", "V": "A"},
        required_letters="BC",
    )

    assert all(
        solution["A"] == "V"
        and solution["V"] == "A"
        for solution in solutions
    )


def test_complete_plugboard_pair_limit():
    solutions = complete_plugboard(
        partial_mapping={},
        required_letters="AB",
        max_pairs=0,
    )

    assert solutions == [
        {"A": "A", "B": "B"}
    ]


def test_complete_plugboard_solution_limit():
    solutions = complete_plugboard(
        partial_mapping={},
        required_letters="ABCD",
        max_solutions=2,
    )

    assert len(solutions) == 2


# Test 14

from bombe.verify import find_valid_completions


def test_find_valid_completion_without_plugboard():
    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        positions="AAA",
        plugboard=""
    )

    ciphertext = machine.encrypt(plaintext)

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    solutions = find_valid_completions(
        ciphertext,
        plaintext,
        candidate,
        required_letters="HELLOWRD",
        max_solutions=100,
    )

    assert len(solutions) > 0


def test_find_valid_completion_preserves_mapping():
    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        positions="AAA",
        plugboard="AV"
    )

    ciphertext = machine.encrypt(plaintext)

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {
            "A": "V",
            "V": "A",
        },
    }

    solutions = find_valid_completions(
        ciphertext,
        plaintext,
        candidate,
        required_letters="HELLOWRD",
        max_solutions=100,
    )

    assert len(solutions) > 0

    for solution in solutions:
        assert solution["A"] == "V"
        assert solution["V"] == "A"


# Test 14

def test_plugboard_completion_can_use_external_letter():
    solutions = complete_plugboard(
        partial_mapping={},
        required_letters="A",
        max_pairs=1,
        max_solutions=100,
    )

    # The existing implementation only considers
    # partners inside required_letters.
    assert any(
        solution.get("A") == "V"
        and solution.get("V") == "A"
        for solution in solutions
    )


# Test 15

from bombe.propagation import (
    extend_mapping_with_constraints,
)

def test_extend_mapping_detects_conflict():
    import networkx as nx

    menu = nx.MultiGraph()
    menu.add_edge("A", "B", position=0)

    rotor_maps = {
        0: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    }

    result = extend_mapping_with_constraints(
        menu=menu,
        rotor_maps=rotor_maps,
        initial_mapping={"C": "D", "D": "C"},
        start_letter="A",
        guess="A",
    )

    assert result is None


# Test 16

def test_extend_mapping_successful_propagation():
    import networkx as nx

    menu = nx.MultiGraph()
    menu.add_edge("A", "B", position=0)

    # This artificial rotor map swaps A and B.
    rotor_maps = {
        0: "BACDEFGHIJKLMNOPQRSTUVWXYZ"
    }

    result = extend_mapping_with_constraints(
        menu=menu,
        rotor_maps=rotor_maps,
        initial_mapping={"C": "D", "D": "C"},
        start_letter="A",
        guess="A",
    )

    assert result is not None

    # Existing plugboard connections are preserved.
    assert result["C"] == "D"
    assert result["D"] == "C"

    # A is unplugged.
    assert result["A"] == "A"

    # The menu constraint infers that B is unplugged.
    assert result["B"] == "B"


# Test 17

from bombe.propagation import solve_menu_constraints

def test_solve_menu_constraints_valid_solution():
    import networkx as nx

    menu = nx.MultiGraph()
    menu.add_edge("A", "B", position=0)

    rotor_maps = {
        0: "BACDEFGHIJKLMNOPQRSTUVWXYZ"
    }

    solutions = solve_menu_constraints(
        menu=menu,
        rotor_maps=rotor_maps,
        max_solutions=100,
    )

    assert len(solutions) > 0

    # Identity plugboard satisfies the menu.
    assert any(
        solution.get("A") == "A"
        and solution.get("B") == "B"
        for solution in solutions
    )


def test_solve_menu_constraints_preserves_pairs():
    import networkx as nx

    menu = nx.MultiGraph()
    menu.add_edge("A", "B", position=0)

    rotor_maps = {
        0: "BACDEFGHIJKLMNOPQRSTUVWXYZ"
    }

    solutions = solve_menu_constraints(
        menu=menu,
        rotor_maps=rotor_maps,
        initial_mapping={"C": "D", "D": "C"},
        max_solutions=100,
    )

    assert len(solutions) > 0

    assert all(
        solution["C"] == "D"
        and solution["D"] == "C"
        for solution in solutions
    )


# Test 18

from bombe.verify import verify_menu_solutions
from bombe.search import generate_rotor_maps

def test_verify_menu_solutions_real_enigma():
    import networkx as nx

    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        plugboard="",
    )

    ciphertext = machine.encrypt(plaintext)

    menu = nx.MultiGraph()

    for position, (p, c) in enumerate(
        zip(plaintext, ciphertext)
    ):
        menu.add_edge(p, c, position=position)

    rotor_maps = generate_rotor_maps(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        message_length=len(plaintext),
    )

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    verified = verify_menu_solutions(
        ciphertext=ciphertext,
        crib=plaintext,
        candidate=candidate,
        menu=menu,
        rotor_maps=rotor_maps,
        max_solutions=100,
    )

    assert len(verified) > 0


# Test 19

def test_verify_menu_solutions_with_real_plugboard():
    import networkx as nx

    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        plugboard="AV",
    )

    ciphertext = machine.encrypt(plaintext)

    menu = nx.MultiGraph()

    for position, (p, c) in enumerate(
        zip(plaintext, ciphertext)
    ):
        menu.add_edge(p, c, position=position)

    rotor_maps = generate_rotor_maps(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        message_length=len(plaintext),
    )

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {
            "A": "V",
            "V": "A",
        },
    }

    verified = verify_menu_solutions(
        ciphertext=ciphertext,
        crib=plaintext,
        candidate=candidate,
        menu=menu,
        rotor_maps=rotor_maps,
        max_solutions=100,
    )

    assert len(verified) > 0

    assert all(
        mapping["A"] == "V"
        and mapping["V"] == "A"
        for mapping in verified
    )


# Test 20

from bombe.verify import mapping_to_pairs

def test_recover_plugboard_without_initial_mapping():
    import networkx as nx

    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        plugboard="AV",
    )

    ciphertext = machine.encrypt(plaintext)

    menu = nx.MultiGraph()

    for position, (p, c) in enumerate(
        zip(plaintext, ciphertext)
    ):
        menu.add_edge(p, c, position=position)

    rotor_maps = generate_rotor_maps(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        message_length=len(plaintext),
    )

    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    verified = verify_menu_solutions(
        ciphertext=ciphertext,
        crib=plaintext,
        candidate=candidate,
        menu=menu,
        rotor_maps=rotor_maps,
        max_solutions=100,
    )

    assert len(verified) > 0
    
    # Inspect the recovered plugboard configurations.
    print("\nNumber of verified solutions:", len(verified))

    for index, mapping in enumerate(verified[:10], start=1):
        pairs = mapping_to_pairs(mapping)
        print(f"Solution {index}: {' '.join(pairs)}")

    original_pair_found = any(
        mapping.get("A") == "V"
        and mapping.get("V") == "A"
        for mapping in verified
    )

    print("Original AV connection recovered:", original_pair_found)

    assert original_pair_found, (
    "The solver did not recover the original AV connection"
    )


# Test 21

from bombe.report import (
    format_bombe_result,
    print_bombe_results,
)


def test_format_bombe_result():
    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
    }

    mapping = {
        "A": "V",
        "V": "A",
        "C": "H",
        "H": "C",
    }

    result = format_bombe_result(candidate, mapping)

    assert result["rotors"] == "I-II-III"
    assert result["positions"] == "AAA"
    assert result["plugboard"] == "AV CH"
    assert result["plugboard_pairs"] == 2
    assert result["status"] == "verified"


def test_print_bombe_results(capsys):
    candidate = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "crib_offset": 0,
    }

    mappings = [
        {"A": "V", "V": "A"},
    ]

    print_bombe_results(candidate, mappings)

    output = capsys.readouterr().out

    assert "BOMBE RESULTS" in output
    assert "Verified solutions: 1" in output
    assert "Positions:    AAA" in output
    assert "AV" in output
