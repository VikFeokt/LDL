cmd.load("5jq1.pdb", "crystal")
cmd.load("lacnac.vinardo.pdbqt", "lacnac")
cmd.load("sia26.vinardo.pdbqt", "sia26")
cmd.load("sia23.vinardo.pdbqt", "sia23")
cmd.select("ca", "(crystal and resn CA and chain A) within 4.0 of (crystal and resn ZPF and chain A)")

for lig in ["lacnac", "sia26", "sia23"]:
    print(f"=== {lig.upper()} (Vinardo) ===")
    for s in range(1, min(6, cmd.count_states(lig) + 1)):
        d3 = cmd.get_distance("ca", f"{lig} and resn GAL and name O3", state=s)
        d4 = cmd.get_distance("ca", f"{lig} and resn GAL and name O4", state=s)
        print(f"Mode {s:2d}: O3-Ca = {d3:5.2f} A | O4-Ca = {d4:5.2f} A")
