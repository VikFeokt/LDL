
import csv
from pathlib import Path

# Ищем исходный файл в текущей папке
files = list(Path(".").glob("*_DECOMP_results_new.dat"))

if len(files) != 1:
    raise SystemExit(
        f"Ожидался один *_DECOMP_results_new.dat, найдено: {len(files)}"
    )

input_file = files[0]
prefix = input_file.name.split("_DECOMP")[0]
output_file = Path(
    f"{prefix}_per_residue_energy_decomposition.dat"
)

with input_file.open("r", newline="") as f:
    lines = f.readlines()

# Находим DELTAS
try:
    deltas_start = next(
        i for i, line in enumerate(lines)
        if line.strip() == "DELTAS:"
    )
except StopIteration:
    raise SystemExit("Раздел DELTAS не найден.")

# Находим Total Energy Decomposition внутри DELTAS
total_start = None

for i in range(deltas_start + 1, len(lines)):
    if lines[i].strip() == "Total Energy Decomposition:":
        total_start = i
        break

if total_start is None:
    raise SystemExit(
        "Total Energy Decomposition внутри DELTAS не найден."
    )

# Определяем конец таблицы Total
end = len(lines)

for i in range(total_start + 1, len(lines)):
    if lines[i].strip() in (
        "Sidechain Energy Decomposition:",
        "Backbone Energy Decomposition:"
    ):
        end = i
        break

# Компоненты в исходном порядке MMPBSA.py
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

# Формируем названия всех столбцов
columns = ["Residue", "Location"]

for component in components:
    columns.extend([
        f"{component}_Average",
        f"{component}_SD",
        f"{component}_SEM"
    ])

# Сохраняем все найденные строки без фильтрации
with output_file.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=columns,
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(data)

print(f"\nИсходный файл: {input_file}")
print(f"Создан файл: {output_file}")
print(f"Количество строк: {len(data)}")
print("Раздел: DELTAS / Total Energy Decomposition")
print("Фильтрация остатков: отсутствует")
