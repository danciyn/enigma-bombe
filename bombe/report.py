from bombe.verify import mapping_to_pairs


def format_bombe_result(candidate, mapping):
    """
    Convert a verified Bombe candidate into a
    readable results dictionary.
    """
    pairs = sorted(mapping_to_pairs(mapping))

    return {
        "rotors": "-".join(candidate["rotors"]),
        "positions": candidate["positions"],
        "rings": candidate["rings"],
        "reflector": candidate["reflector"],
        "crib_offset": candidate["crib_offset"],
        "plugboard": " ".join(pairs),
        "plugboard_pairs": len(pairs),
        "status": "verified",
    }


def print_bombe_results(candidate, mappings, limit=10):
    """
    Print verified Bombe solutions in a
    presentation-friendly format.
    """
    print("\n=== BOMBE RESULTS ===")
    print(f"Verified solutions: {len(mappings)}")

    for index, mapping in enumerate(mappings[:limit], start=1):
        result = format_bombe_result(candidate, mapping)

        print(f"\nCandidate #{index}")
        print(f"  Rotors:       {result['rotors']}")
        print(f"  Positions:    {result['positions']}")
        print(f"  Rings:        {result['rings']}")
        print(f"  Reflector:    {result['reflector']}")
        print(f"  Crib offset:  {result['crib_offset']}")
        print(f"  Plugboard:    {result['plugboard'] or '(none)'}")
        print(f"  Pair count:   {result['plugboard_pairs']}")
        print(f"  Status:       {result['status']}")

    if len(mappings) > limit:
        print(f"\n... and {len(mappings) - limit} more solutions")
