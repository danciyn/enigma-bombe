import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import time

from enigma.machine import EnigmaMachine
from bombe.crib import find_crib_alignments
from bombe.search import search_bombe
from bombe.verify import classify_candidate
from bombe.menu import build_menu
from bombe.search import generate_rotor_maps
from bombe.verify import verify_menu_solutions
from bombe.report import format_bombe_result
from bombe.visualisation import draw_bombe_menu


st.set_page_config(
    page_title="Enigma & Bombe Simulator",
    page_icon="🔐",
    layout="wide",
)

st.title("🔐 Enigma & Bombe Simulator")

st.markdown(
    """
    An interactive simulation of the historical
    Enigma cipher machine and the logical principles
    behind the Turing–Welchman Bombe.
    """
)

tab1, tab2, tab3 = st.tabs([
    "Enigma Simulator",
    "Bombe Cryptanalysis",
    "Results & Visualization",
])

with tab1:
    st.header("Enigma Machine")

    col1, col2 = st.columns(2)

    with col1:
        rotor_left = st.selectbox(
            "Left Rotor",
            ["I", "II", "III", "IV", "V"],
            index=0,
        )

        rotor_middle = st.selectbox(
            "Middle Rotor",
            ["I", "II", "III", "IV", "V"],
            index=1,
        )

        rotor_right = st.selectbox(
            "Right Rotor",
            ["I", "II", "III", "IV", "V"],
            index=2,
        )

        reflector = st.selectbox(
            "Reflector",
            ["B", "C"],
        )

    with col2:
        positions = st.text_input(
            "Starting Positions",
            value="AAA",
        ).upper()

        rings = st.text_input(
            "Ring Settings",
            value="AAA",
        ).upper()

        plugboard = st.text_input(
            "Plugboard Connections",
            value="AV BS CG DL FU",
        ).upper()

    message = st.text_area(
        "Message",
        value="HELLOWORLD",
    )

    if st.button("Encrypt / Decrypt"):
        try:
            if len(set([
                rotor_left,
                rotor_middle,
                rotor_right,
            ])) != 3:
                st.error("Select three different rotors.")

            elif (
                len(positions) != 3
                or len(rings) != 3
                or not positions.isalpha()
                or not rings.isalpha()
                or not positions.isascii()
                or not rings.isascii()
            ):
                st.error(
                    "Positions and rings must contain "
                    "exactly three letters A-Z."
                )

            else:
                machine = EnigmaMachine(
                    rotors=(
                        rotor_left,
                        rotor_middle,
                        rotor_right,
                    ),
                    positions=positions,
                    rings=rings,
                    reflector=reflector,
                    plugboard=plugboard,
                )

                result = machine.encrypt(message)

                st.success("Transformation completed!")

                st.code(result)

        except (ValueError, KeyError) as error:
            st.error(str(error))


with tab2:
    st.header("Bombe Cryptanalysis")

    st.markdown(
        """
        Use a suspected plaintext fragment (**crib**)
        to investigate an intercepted Enigma message.

        The Bombe searches for rotor settings and
        plugboard assignments consistent with the crib.
        """
    )

    ciphertext = st.text_area(
        "Intercepted Ciphertext",
        value="ILBDVVMTVZ",
        key="bombe_ciphertext",
    ).upper()

    crib = st.text_input(
        "Known or Suspected Plaintext (Crib)",
        value="HELLOWORLD",
        key="bombe_crib",
    ).upper()

    st.subheader("Search Configuration")

    col1, col2 = st.columns(2)

    with col1:
        bombe_positions = st.text_input(
            "Starting Rotor Position",
            value="AAA",
            key="bombe_start",
        ).upper()

        bombe_rotors = st.selectbox(
            "Rotor Order",
            ["I-II-III", "I-III-II", "II-I-III"],
            key="bombe_rotors",
        )

    with col2:
        bombe_rings = st.text_input(
            "Ring Settings",
            value="AAA",
            key="bombe_rings",
        ).upper()

        bombe_reflector = st.selectbox(
            "Reflector",
            ["B", "C"],
            key="bombe_reflector",
        )

    if st.button("Validate Crib", type="primary"):
        clean_ciphertext = "".join(
            c for c in ciphertext if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )

        clean_crib = "".join(
            c for c in crib if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )

        if not clean_ciphertext:
            st.error("Please enter ciphertext.")

        elif not clean_crib:
            st.error("Please enter a crib.")

        elif len(clean_crib) > len(clean_ciphertext):
            st.error(
                "The crib cannot be longer than the ciphertext."
            )

        elif (
            len(bombe_positions) != 3
            or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                   for c in bombe_positions)
            or len(bombe_rings) != 3
            or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                   for c in bombe_rings)
        ):
            st.error(
                "Rotor positions and ring settings must "
                "each contain exactly three letters A-Z."
            )

        else:
            st.success("Inputs validated successfully!")

            st.write(
                "Ciphertext length:",
                len(clean_ciphertext),
            )

            st.write(
                "Crib length:",
                len(clean_crib),
            )


            alignments = find_crib_alignments(
                clean_ciphertext,
                clean_crib,
            )

            st.write(
                "Total alignment positions:",
                len(clean_ciphertext) - len(clean_crib) + 1,
            )

            st.write(
                "Valid crib alignments:",
                len(alignments),
            )

            if alignments:
                st.success(
                    f"Found {len(alignments)} possible "
                    "crib alignment(s)."
                )

                st.write("Valid starting offsets:", alignments)

            else:
                st.warning(
                    "No valid crib alignments found. "
                    "Every possible alignment contains "
                    "a letter that encrypts to itself."
                )


    st.divider()
    st.subheader("Rotor Position Search")

    search_count = st.slider(
        "Number of rotor positions to search",
        min_value=1,
        max_value=26,
        value=3,
        key="bombe_search_count",
    )

    if st.button("Run Bombe Search", type="primary"):
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        clean_ciphertext = "".join(
            c for c in ciphertext if c in alphabet
        )
        clean_crib = "".join(
            c for c in crib if c in alphabet
        )

        if not clean_ciphertext or not clean_crib:
            st.error("Enter both ciphertext and a crib.")

        elif len(clean_crib) > len(clean_ciphertext):
            st.error("The crib is longer than the ciphertext.")

        elif (
            len(bombe_positions) != 3
            or any(c not in alphabet for c in bombe_positions)
            or len(bombe_rings) != 3
            or any(c not in alphabet for c in bombe_rings)
        ):
            st.error("Positions and rings must be three A-Z letters.")

        else:
            start_index = (
                alphabet.index(bombe_positions[0]) * 676
                + alphabet.index(bombe_positions[1]) * 26
                + alphabet.index(bombe_positions[2])
            )

            candidate_positions = [
                alphabet[(index // 676) % 26]
                + alphabet[(index // 26) % 26]
                + alphabet[index % 26]
                for index in (
                    (start_index + i) % (26 ** 3)
                    for i in range(search_count)
                )
            ]

            rotor_order = tuple(bombe_rotors.split("-"))

            with st.spinner("Running Bombe search..."):
                candidates = search_bombe(
                    ciphertext=clean_ciphertext,
                    crib=clean_crib,
                    rotors=rotor_order,
                    rings=bombe_rings,
                    reflector=bombe_reflector,
                    candidate_positions=candidate_positions,
                )

            st.success("Bombe search completed!")

            st.write(
                "Rotor positions searched:",
                len(candidate_positions),
            )

            st.write(
                "Partial candidates found:",
                len(candidates),
            )


            if candidates:
                results = []

                for candidate in candidates:
                    status = classify_candidate(
                        ciphertext=clean_ciphertext,
                        crib=clean_crib,
                        candidate=candidate,
                    )

                    mapping = candidate["plugboard_mapping"]

                    pair_count = sum(
                        1
                        for a, b in mapping.items()
                        if a < b and a != b
                    )

                    results.append({
                        "Rotors": "-".join(candidate["rotors"]),
                        "Positions": candidate["positions"],
                        "Rings": candidate["rings"],
                        "Reflector": candidate["reflector"],
                        "Crib Offset": candidate["crib_offset"],
                        "Known Plugboard Pairs": pair_count,
                        "Status": status,
                    })

                verified_count = sum(
                    result["Status"] == "verified"
                    for result in results
                )

                incomplete_count = sum(
                    result["Status"] == "incomplete"
                    for result in results
                )

                invalid_count = sum(
                    result["Status"] == "invalid"
                    for result in results
                )

                col1, col2, col3 = st.columns(3)

                col1.metric("Verified", verified_count)
                col2.metric("Incomplete", incomplete_count)
                col3.metric("Invalid", invalid_count)

                st.dataframe(
                    results,
                    use_container_width=True,
                    hide_index=True,
                )

                st.info(
                    "Verified candidates reproduce the crib "
                    "using their current plugboard mappings. "
                    "Incomplete candidates may require "
                    "additional plugboard connections."
                )

            else:
                st.warning(
                    "No candidates survived the constraints "
                    "within the selected search range."
                )
    
    st.divider()
    st.subheader("Plugboard Recovery")

    st.markdown(
        "Attempt to recover plugboard connections using "
        "menu constraint propagation and backtracking."
    )

    recovery_limit = st.slider(
        "Maximum menu-consistent solutions to examine",
        min_value=10,
        max_value=500,
        value=100,
        step=10,
        key="recovery_limit",
    )

    if st.button("Recover Plugboard Connections"):
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        clean_ciphertext = "".join(
            c for c in ciphertext if c in alphabet
        )
        clean_crib = "".join(
            c for c in crib if c in alphabet
        )

        valid_positions = (
            len(bombe_positions) == 3
            and all(c in alphabet for c in bombe_positions)
        )

        valid_rings = (
            len(bombe_rings) == 3
            and all(c in alphabet for c in bombe_rings)
        )

        if not clean_ciphertext or not clean_crib:
            st.error("Enter ciphertext and a crib.")

        elif len(clean_crib) > len(clean_ciphertext):
            st.error("The crib is longer than the ciphertext.")

        elif not valid_positions or not valid_rings:
            st.error("Positions and rings must be three A-Z letters.")

        else:
            alignments = find_crib_alignments(
                clean_ciphertext,
                clean_crib,
            )

            if not alignments:
                st.warning("No valid crib alignments.")

            else:
                rotor_order = tuple(
                    bombe_rotors.split("-")
                )

                all_verified = []

                with st.spinner("Recovering plugboard..."):
                    for offset in alignments:
                        menu = build_menu(
                            clean_ciphertext,
                            clean_crib,
                            offset,
                        )

                        rotor_maps = generate_rotor_maps(
                            rotors=rotor_order,
                            positions=bombe_positions,
                            rings=bombe_rings,
                            reflector=bombe_reflector,
                            message_length=offset + len(clean_crib),
                        )

                        candidate = {
                            "rotors": rotor_order,
                            "positions": bombe_positions,
                            "rings": bombe_rings,
                            "reflector": bombe_reflector,
                            "crib_offset": offset,
                            "plugboard_mapping": {},
                        }

                        verified = verify_menu_solutions(
                            ciphertext=clean_ciphertext,
                            crib=clean_crib,
                            candidate=candidate,
                            menu=menu,
                            rotor_maps=rotor_maps,
                            max_solutions=recovery_limit,
                        )

                        for mapping in verified:
                            all_verified.append(
                                format_bombe_result(
                                    candidate,
                                    mapping,
                                )
                            )

                if all_verified:
                    st.session_state["verified_bombe_results"] = all_verified
                    st.success(
                        f"Found {len(all_verified)} "
                        "verified plugboard configuration(s)!"
                    )

                    st.dataframe(
                        all_verified,
                        use_container_width=True,
                        hide_index=True,
                    )

                else:
                    st.session_state["verified_bombe_results"] = []
                    st.warning(
                        "No verified completions found within "
                        "the selected solution limit. This "
                        "does not prove that no solution exists."
                    )
    
    st.divider()
    st.subheader("Integrated Bombe Search")

    st.markdown(
        "Search multiple rotor positions, solve the menu "
        "constraints, and verify plugboard configurations "
        "automatically."
    )

    if st.button("Run Integrated Bombe Search"):
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        clean_ciphertext = "".join(
            c for c in ciphertext.upper() if c in alphabet
        )
        clean_crib = "".join(
            c for c in crib.upper() if c in alphabet
        )

        valid_positions = (
            len(bombe_positions) == 3
            and all(c in alphabet for c in bombe_positions)
        )

        valid_rings = (
            len(bombe_rings) == 3
            and all(c in alphabet for c in bombe_rings)
        )

        if not clean_ciphertext or not clean_crib:
            st.error("Enter both ciphertext and a crib.")

        elif len(clean_crib) > len(clean_ciphertext):
            st.error("The crib is longer than the ciphertext.")

        elif not valid_positions or not valid_rings:
            st.error("Positions and rings must be three A-Z letters.")

        else:
            alignments = find_crib_alignments(
                clean_ciphertext,
                clean_crib,
            )

            if not alignments:
                st.warning("No valid crib alignments.")

            else:
                start_index = (
                    alphabet.index(bombe_positions[0]) * 676
                    + alphabet.index(bombe_positions[1]) * 26
                    + alphabet.index(bombe_positions[2])
                )

                candidate_positions = [
                    alphabet[(index // 676) % 26]
                    + alphabet[(index // 26) % 26]
                    + alphabet[index % 26]
                    for index in (
                        (start_index + i) % (26 ** 3)
                        for i in range(search_count)
                    )
                ]

                rotor_order = tuple(
                    bombe_rotors.split("-")
                )

                start_time = time.perf_counter()
                all_verified = []

                total_checks = (
                    len(candidate_positions) * len(alignments)
                )
                completed_checks = 0

                progress = st.progress(0)

                with st.spinner("Running integrated Bombe search..."):
                    for position in candidate_positions:
                        for offset in alignments:
                            menu = build_menu(
                                clean_ciphertext,
                                clean_crib,
                                offset,
                            )

                            rotor_maps = generate_rotor_maps(
                                rotors=rotor_order,
                                positions=position,
                                rings=bombe_rings,
                                reflector=bombe_reflector,
                                message_length=offset + len(clean_crib),
                            )

                            candidate = {
                                "rotors": rotor_order,
                                "positions": position,
                                "rings": bombe_rings,
                                "reflector": bombe_reflector,
                                "crib_offset": offset,
                                "plugboard_mapping": {},
                            }

                            verified = verify_menu_solutions(
                                ciphertext=clean_ciphertext,
                                crib=clean_crib,
                                candidate=candidate,
                                menu=menu,
                                rotor_maps=rotor_maps,
                                max_solutions=recovery_limit,
                            )

                            for mapping in verified:
                                all_verified.append(
                                    format_bombe_result(
                                        candidate,
                                        mapping,
                                    )
                                )

                            completed_checks += 1
                            progress.progress(
                                completed_checks / total_checks
                            )

                elapsed_time = time.perf_counter() - start_time

                positions_per_second = (
                    len(candidate_positions) / elapsed_time
                    if elapsed_time > 0
                    else 0
                )

                st.session_state["integrated_bombe_performance"] = {
                    "elapsed_time": elapsed_time,
                    "positions_searched": len(candidate_positions),
                    "alignments_checked": total_checks,
                    "positions_per_second": positions_per_second,
                    "verified_count": len(all_verified),
                }

                st.session_state[
                    "integrated_bombe_results"
                ] = all_verified

                st.success("Integrated Bombe search completed!")

                
                st.subheader("Search Performance")

                perf_col1, perf_col2, perf_col3 = st.columns(3)

                perf_col1.metric(
                    "Execution Time",
                    f"{elapsed_time:.3f} s",
                )

                perf_col2.metric(
                    "Rotor Positions / Second",
                    f"{positions_per_second:.2f}",
                )

                perf_col3.metric(
                    "Position-Alignment Checks",
                    total_checks,
                )

                st.write(
                    "Rotor positions searched:",
                    len(candidate_positions),
                )

                st.write(
                    "Valid crib alignments:",
                    len(alignments),
                )

                st.write(
                    "Verified configurations:",
                    len(all_verified),
                )

                if all_verified:
                    st.dataframe(
                        all_verified,
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.warning(
                        "No verified configurations were found "
                        "within the selected search limits."
                    )

with tab3:
    st.header("Results & Visualization")

    verified_results = st.session_state.get(
    "integrated_bombe_results",
    st.session_state.get("verified_bombe_results", []),
    )

    if "integrated_bombe_results" in st.session_state:
        st.caption("Showing results from Integrated Bombe Search")
    elif "verified_bombe_results" in st.session_state:
        st.caption("Showing results from Plugboard Recovery")
    
    if not verified_results:
        st.info(
            "Run Plugboard Recovery in the "
            "Bombe Cryptanalysis tab to see results here."
        )

    else:
        st.subheader("Recovered Enigma Configurations")

        col1, col2 = st.columns(2)

        col1.metric(
            "Verified Configurations",
            len(verified_results),
        )

        unique_positions = {
            result["positions"]
            for result in verified_results
        }

        col2.metric(
            "Rotor Positions Represented",
            len(unique_positions),
        )

        st.dataframe(
            verified_results,
            use_container_width=True,
            hide_index=True,
        )

        
        st.subheader("Export Results")

        import csv
        import io

        output = io.StringIO()

        writer = csv.DictWriter(
            output,
            fieldnames=list(verified_results[0].keys()),
        )

        writer.writeheader()
        writer.writerows(verified_results)

        st.download_button(
            label="Download Verified Results (CSV)",
            data=output.getvalue(),
            file_name="bombe_verified_results.csv",
            mime="text/csv",
        )

        st.subheader("Plugboard Pair Distribution")

        pair_counts = {}

        for result in verified_results:
            count = result["plugboard_pairs"]
            pair_counts[count] = pair_counts.get(count, 0) + 1

        chart_data = [
            {
                "Plugboard Pairs": count,
                "Verified Configurations": frequency,
            }
            for count, frequency in sorted(pair_counts.items())
        ]

        st.bar_chart(
            chart_data,
            x="Plugboard Pairs",
            y="Verified Configurations",
        )

        st.caption(
            "These configurations reproduce the selected crib. "
            "They are not necessarily unique original keys. "
            "Results may also be limited by the search bound."
        )

        st.subheader("Bombe Menu Graph")

        menu_ciphertext = st.session_state.get(
            "bombe_ciphertext", ""
        ).upper()

        menu_crib = st.session_state.get(
            "bombe_crib", ""
        ).upper()

        clean_ciphertext = "".join(
            c for c in menu_ciphertext
            if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )

        clean_crib = "".join(
            c for c in menu_crib
            if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )

        alignments = find_crib_alignments(
            clean_ciphertext,
            clean_crib,
        ) if clean_ciphertext and clean_crib else []

        if alignments:
            selected_offset = st.selectbox(
                "Select Crib Alignment",
                alignments,
            )

            menu = build_menu(
                clean_ciphertext,
                clean_crib,
                selected_offset,
            )

            fig = draw_bombe_menu(menu)
            st.pyplot(fig)
            plt.close(fig)

            
            st.subheader("Menu Statistics")

            node_count = menu.number_of_nodes()
            edge_count = menu.number_of_edges()
            component_count = nx.number_connected_components(menu)

            # Independent cycle count for an undirected
            # multigraph, including parallel edges.
            cycle_count = (
                edge_count - node_count + component_count
            )

            col1, col2 = st.columns(2)

            col1.metric("Letters", node_count)
            col2.metric("Connections", edge_count)

            col3, col4 = st.columns(2)

            col3.metric("Components", component_count)
            col4.metric("Independent Cycles", cycle_count)

            if cycle_count > 0:
                st.success(
                    "This menu contains cycles that may "
                    "provide additional consistency constraints."
                )
            else:
                st.info(
                    "This menu contains no cycles. "
                    "Its constraints may be weaker than "
                    "those of a menu with interconnected loops."
                )

        else:
            st.warning(
                "No valid crib alignment is available "
                "for menu visualization."
            )
