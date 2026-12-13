
import csv
from pathlib import Path

files = list(Path(".").glob("*_DECOMP_results_new.dat"))

if len(files) != 1:
    raise SystemExit(
        f"One was expected *_DECOMP_results_new.dat, was found: {len(files)}"
    )

input_file = files[0]
prefix = input_file.name.split("_DECOMP")[0]
output_file = Path(
    f"{prefix}_per_residue_energy_decomposition.dat"
)

with input_file.open("r", newline="") as f:
    lines = f.readlines()

# Search for DELTAS
try:
    deltas_start = next(
        i for i, line in enumerate(lines)
        if line.strip() == "DELTAS:"
    )
except StopIteration:
    raise SystemExit("DELTAS was not found.")

# Search for Total Energy Decomposition in DELTAS
total_start = None

for i in range(deltas_start + 1, len(lines)):
    if lines[i].strip() == "Total Energy Decomposition:":
        total_start = i
        break

if total_start is None:
    raise SystemExit(
        "Total Energy Decomposition внутри DELTAS was not found."
    )

# Define the end of the Total Table
end = len(lines)

for i in range(total_start + 1, len(lines)):
    if lines[i].strip() in (
        "Sidechain Energy Decomposition:",
        "Backbone Energy Decomposition:"
    ):
        end = i
        break

# Components in the starting order of MMPBSA.py
components = [
    "Internal",
    "VDWAALS",
    "EEL",
    "EGB",
    "ESURF",
    "TOTAL"
]

reader = csv.reader(lines[total_start + 1:end])

data = []
header_found = False

for row in reader:
    if not row:
        continue

    if row[0].strip() == "Residue":
        header_found = True
        continue

    if not header_found or len(row) < 20:
        continue

    residue = "_".join(row[0].split())
    location = row[1].strip()

    try:
        values = [float(x) for x in row[2:20]]
    except ValueError:
        continue

    record = {
        "Residue": residue,
        "Location": location
    }

    for i, component in enumerate(components):
        offset = i * 3

        record[f"{component}_Average"] = values[offset]
        record[f"{component}_SD"] = values[offset + 1]
        record[f"{component}_SEM"] = values[offset + 2]

    data.append(record)

if not data:
    raise SystemExit("Данные в таблице не найдены.")

# Name all the columns
columns = ["Residue", "Location"]

for component in components:
    columns.extend([
        f"{component}_Average",
        f"{component}_SD",
        f"{component}_SEM"
    ])

# Safe all without filtering
with output_file.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=columns,
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(data)

print(f"\nSource file: {input_file}")
print(f"New-made file: {output_file}")
print(f"Number of lines: {len(data)}")
print("Section: DELTAS / Total Energy Decomposition")
print("Filtering of remaining items: none")
