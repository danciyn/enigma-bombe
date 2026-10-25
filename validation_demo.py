from enigma.machine import EnigmaMachine
from bombe.crib import find_crib_alignments
from bombe.menu import build_menu
from bombe.search import generate_rotor_maps
from bombe.verify import verify_menu_solutions
from bombe.propagation import validate_mapping


plaintext = "WEATHERREPORT"

settings = {
    "rotors": ("I", "II", "III"),
    "positions": "AAA",
    "rings": "AAA",
    "reflector": "B",
    "plugboard": "AV BS CG DL FU",
}

machine = EnigmaMachine(**settings)
ciphertext = machine.encrypt(plaintext)

print("=== VALIDATION DEMO ===")
print("Plaintext:", plaintext)
print("Ciphertext:", ciphertext)
print("Original plugboard:", settings["plugboard"])

alignments = find_crib_alignments(
    ciphertext,
    plaintext,
)

print("Valid crib alignments:", alignments)

menu = build_menu(
    ciphertext,
    plaintext,
    0,
)

rotor_maps = generate_rotor_maps(
    rotors=settings["rotors"],
    positions=settings["positions"],
    rings=settings["rings"],
    reflector=settings["reflector"],
    message_length=len(plaintext),
)

candidate = {
    "rotors": settings["rotors"],
    "positions": settings["positions"],
    "rings": settings["rings"],
    "reflector": settings["reflector"],
    "crib_offset": 0,
    "plugboard_mapping": {},
}

verified = verify_menu_solutions(
    ciphertext=ciphertext,
    crib=plaintext,
    candidate=candidate,
    menu=menu,
    rotor_maps=rotor_maps,
    max_solutions=500,
)

print("Verified configurations:", len(verified))

original_pairs = {
    frozenset(pair)
    for pair in settings["plugboard"].split()
}

original_connections_found = any(
    all(
        mapping.get(a) == b and mapping.get(b) == a
        for a, b in (tuple(pair) for pair in original_pairs)
    )
    for mapping in verified
)

print(
    "All original plugboard connections recovered:",
    original_connections_found,
)

assert 0 in alignments
assert len(verified) > 0

original_mapping = {
    letter: letter
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
}

for pair in settings["plugboard"].split():
    a, b = pair
    original_mapping[a] = b
    original_mapping[b] = a

original_menu_valid = validate_mapping(
    menu,
    rotor_maps,
    original_mapping,
)

print(
    "Original plugboard satisfies menu constraints:",
    original_menu_valid,
)

assert original_menu_valid, (
    "The original plugboard should satisfy "
    "the menu constraints."
)


known_candidate = {
    **candidate,
    "plugboard_mapping": original_mapping,
}

known_verified = verify_menu_solutions(
    ciphertext=ciphertext,
    crib=plaintext,
    candidate=known_candidate,
    menu=menu,
    rotor_maps=rotor_maps,
    max_solutions=10,
)

print(
    "Verified with original plugboard supplied:",
    len(known_verified),
)

assert len(known_verified) > 0, (
    "The solver should accept the original "
    "plugboard as a valid starting mapping."
)

print("ORIGINAL PLUGBOARD TEST PASSED")

print("VALIDATION PASSED")