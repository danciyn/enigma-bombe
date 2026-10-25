import matplotlib.pyplot as plt
import networkx as nx


def draw_bombe_menu(menu):
    """
    Draw a readable Bombe menu graph.

    Nodes represent letters.
    Edges represent crib relationships.
    Edge labels indicate zero-based message positions.
    """
    fig, ax = plt.subplots(figsize=(12, 8))

    fig.patch.set_facecolor("#111827")
    ax.set_facecolor("#111827")

    positions = nx.spring_layout(
        menu,
        seed=42,
        k=1.8,
        iterations=200,
    )

    nx.draw_networkx_nodes(
        menu,
        positions,
        ax=ax,
        node_size=1100,
        node_color="#2563EB",
        edgecolors="#93C5FD",
        linewidths=2,
    )

    nx.draw_networkx_labels(
        menu,
        positions,
        ax=ax,
        font_size=12,
        font_weight="bold",
        font_color="white",
    )

    nx.draw_networkx_edges(
        menu,
        positions,
        ax=ax,
        width=2,
        edge_color="#94A3B8",
        alpha=0.8,
    )

    edge_labels = {
        (a, b): str(data["position"])
        for a, b, data in menu.edges(data=True)
    }

    nx.draw_networkx_edge_labels(
        menu,
        positions,
        edge_labels=edge_labels,
        ax=ax,
        font_size=10,
        font_color="#FACC15",
        bbox={
            "facecolor": "#111827",
            "edgecolor": "none",
            "alpha": 0.9,
        },
    )

    ax.set_title(
        "Bombe Crib Menu",
        fontsize=18,
        fontweight="bold",
        color="white",
        pad=20,
    )

    ax.axis("off")
    fig.tight_layout()

    return fig
