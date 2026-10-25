import networkx as nx

from enigma.machine import EnigmaMachine
from bombe.search import generate_rotor_maps
from bombe.verify import verify_menu_solutions
from bombe.report import print_bombe_results


def main():
    print("=== ENIGMA BOMBE RECOVERY DEMO ===")

    # 1. Original Enigma configuration
    plaintext = "HELLOWORLD"

    original_settings = {
        "rotors": ("I", "II", "III"),
        "positions": "AAA",
        "rings": "AAA",
        "reflector": "B",
        "plugboard": "AV",
    }

    machine = EnigmaMachine(**original_settings)
    ciphertext = machine.encrypt(plaintext)

    print("\nOriginal plaintext:", plaintext)
    print("Encrypted message:", ciphertext)
    print("Original plugboard:", original_settings["plugboard"])

    # 2. Construct the crib menu
    menu = nx.MultiGraph()

    for position, (p, c) in enumerate(
        zip(plaintext, ciphertext)
    ):
        menu.add_edge(p, c, position=position)

    # 3. Generate rotor transformations
    rotor_maps = generate_rotor_maps(
        rotors=original_settings["rotors"],
        positions=original_settings["positions"],
        rings=original_settings["rings"],
        reflector=original_settings["reflector"],
        message_length=len(plaintext),
    )

    # 4. Candidate starts with no plugboard knowledge
    candidate = {
        "rotors": original_settings["rotors"],
        "positions": original_settings["positions"],
        "rings": original_settings["rings"],
        "reflector": original_settings["reflector"],
        "crib_offset": 0,
        "plugboard_mapping": {},
    }

    # 5. Solve menu and verify solutions
    verified = verify_menu_solutions(
        ciphertext=ciphertext,
        crib=plaintext,
        candidate=candidate,
        menu=menu,
        rotor_maps=rotor_maps,
        max_solutions=100,
    )

    # 6. Display results
    print_bombe_results(
        candidate=candidate,
        mappings=verified,
        limit=10,
    )

    original_pair_found = any(
        mapping.get("A") == "V"
        and mapping.get("V") == "A"
        for mapping in verified
    )

    print("\nOriginal AV connection recovered:",
          original_pair_found)


if __name__ == "__main__":
    main()
