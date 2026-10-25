import networkx as nx

from bombe.crib import (
    normalize_text,
    get_crib_pairs,
)


def build_menu(ciphertext, crib, offset):
    """
    Build a Bombe menu from an aligned crib.

    Nodes represent letters A-Z.

    Each edge represents one plaintext/ciphertext
    relationship at a specific message position.

    Uses a MultiGraph because the same two letters
    may be connected at multiple positions.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    pairs = get_crib_pairs(ciphertext, crib, offset)

    menu = nx.MultiGraph()

    for i, (plaintext_letter, ciphertext_letter) in enumerate(pairs):
        if plaintext_letter == ciphertext_letter:
            raise ValueError(
                "Invalid crib alignment: a letter "
                "cannot encrypt to itself"
            )

        message_position = offset + i

        menu.add_edge(
            plaintext_letter,
            ciphertext_letter,
            position=message_position,
        )

    return menu


def get_menu_components(menu):
    """Return connected components of the menu."""
    return [
        set(component)
        for component in nx.connected_components(menu)
    ]


def get_menu_cycles(menu):
    """
    Find cycles in the menu's simplified graph.

    Parallel edges are collapsed for this
    structural cycle analysis.
    """
    simple_graph = nx.Graph(menu)
    return nx.cycle_basis(simple_graph)


def get_menu_summary(menu):
    """Return basic menu statistics."""
    return {
        "nodes": menu.number_of_nodes(),
        "edges": menu.number_of_edges(),
        "components": len(get_menu_components(menu)),
        "cycles": len(get_menu_cycles(menu)),
    }