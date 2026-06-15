import os
import glob
import shutil
import random
from datetime import datetime
import pandas as pd
import numpy as np

CLI_I18N = {
    "pt": {
        "welcome": "\n=== GERADOR DE DADOS DE LOGÍSTICA & RECONDIÇÃO (E-WASTE) ===",
        "lang_error": "Opção inválida. Defaulting to English.",
        "select_hq": "\nSelecione a cidade da Central/HQ (Destino dos Resíduos):",
        "mode_select": "\nComo deseja definir as filiais geradoras de resíduos?",
        "mode_opt1": "1: Modo Rápido (Seleciona quantidade de filiais com suas categorias fixas)",
        "mode_opt2": "2: Modo Customizado (Escolher manualmente quais filiais incluir no relatório)",
        "invalid_opt": "Opção inválida. Tente novamente.",
        "num_branches_prompt": "Quantas filiais deseja simular no Modo Rápido? (Mínimo 1, Maksimum {max_b}): ",
        "num_error": "Por favor, digite um número válido entre 1 e {max_b}.",
        "manual_prompt": "Digite os números das cidades escolhidas separadas por vírgula (ex: 1,3,5): ",
        "available_cats": "\n--- MAPA DE CATEGORIAS DISPONÍVEIS (CATEGORIES_MAP) ---",
        "generating": "\nConstruindo matriz de dados dinâmicos para o ano de 2025...",
        "branch_summary": "  -> Filial '{branch}' opera {count} categoria(s) cadastrada(s): {cats}",
        "housekeeping": "\n[HOUSEKEEPING] Movendo {count} arquivo(s) obsoleto(s) para a pasta 'data/archive/'...",
        "success": "\nSucesso! Base de dados gerada com sucesso com {rows} registros.\nSalva em: '{path}'\n",
    },
    "en": {
        "welcome": "\n=== LOGISTICS & E-WASTE RECONDITIONING DATA GENERATOR ===",
        "lang_error": "Invalid option. Padrão definido para Português.",
        "select_hq": "\nSelect the Headquarters/Central city (Waste Destination):",
        "mode_select": "\nHow do you want to define the waste-generating branches?",
        "mode_opt1": "1: Fast Mode (Select branch quantity with their fixed categories)",
        "mode_opt2": "2: Custom Mode (Manually choose which branches to include in the report)",
        "invalid_opt": "Invalid option. Please try again.",
        "num_branches_prompt": "How many branches do you want to simulate in Fast Mode? (Min 1, Max {max_b}): ",
        "num_error": "Please enter a valid number between 1 and {max_b}.",
        "manual_prompt": "Enter the numbers of the chosen cities separated by commas (e.g., 1,3,5): ",
        "available_cats": "\n--- AVAILABLE CATEGORIES MAP (CATEGORIES_MAP) ---",
        "generating": "\nBuilding dynamic data matrix for the year 2025...",
        "branch_summary": "  -> Branch '{branch}' operates {count} registered category(ies): {cats}",
        "housekeeping": "\n[HOUSEKEEPING] Moving {count} obsolete file(s) to 'data/archive/' folder...",
        "success": "\nSuccess! Database successfully generated with {rows} records.\nSaved at: '{path}'\n",
    },
}

CIDADES_POOL = [
    {
        "id": 1,
        "nome": "São Paulo - SP",
        "lat": -23.5505,
        "lon": -46.6333,
        "categories": ["Large Equipment", "Screens/Monitors", "Small Equipment"],
    },
    {
        "id": 2,
        "nome": "Rio de Janeiro - RJ",
        "lat": -22.9068,
        "lon": -43.1729,
        "categories": ["Screens/Monitors", "Small Equipment"],
    },
    {
        "id": 3,
        "nome": "Belo Horizonte - MG",
        "lat": -19.9173,
        "lon": -43.9345,
        "categories": ["Large Equipment", "Small Equipment"],
    },
    {
        "id": 4,
        "nome": "Recife - PE",
        "lat": -8.0543,
        "lon": -34.8813,
        "categories": ["Small Equipment"],
    },
    {
        "id": 5,
        "nome": "Manaus - AM",
        "lat": -3.1190,
        "lon": -60.0217,
        "categories": ["Large Equipment"],
    },
    {
        "id": 6,
        "nome": "Porto Alegre - RS",
        "lat": -30.0346,
        "lon": -51.2177,
        "categories": ["Screens/Monitors", "Small Equipment"],
    },
    {
        "id": 7,
        "nome": "Salvador - BA",
        "lat": -12.9714,
        "lon": -38.5014,
        "categories": ["Screens/Monitors"],
    },
    {
        "id": 8,
        "nome": "Curitiba - PR",
        "lat": -25.4290,
        "lon": -49.2671,
        "categories": ["Large Equipment", "Screens/Monitors", "Small Equipment"],
    },
    {
        "id": 9,
        "nome": "Brasília - DF",
        "lat": -15.7938,
        "lon": -47.8828,
        "categories": ["Small Equipment"],
    },
    {
        "id": 10,
        "nome": "Fortaleza - CE",
        "lat": -3.7172,
        "lon": -38.5434,
        "categories": ["Screens/Monitors"],
    },
]

CATEGORIES_MAP = {1: "Large Equipment", 2: "Screens/Monitors", 3: "Small Equipment"}

DISPOSAL_OPTS = ["Recycling", "Co-processing", "Sanitary Landfill"]


def run_housekeeping(raw_dir, archive_dir, texts):
    os.makedirs(archive_dir, exist_ok=True)
    existing_files = glob.glob(os.path.join(raw_dir, "*.parquet"))

    if existing_files:
        print(texts["housekeeping"].format(count=len(existing_files)))
        for file_path in existing_files:
            file_name = os.path.basename(file_path)
            shutil.move(file_path, os.path.join(archive_dir, file_name))


def haversine_distance(lat1, lon1, lat2, lon2):
    r = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))
    return round(r * c, 2)


def main():
    print("\nSelect Language / Selecione o Idioma:")
    print("1: Português (PT)")
    print("2: English (EN)")
    lang_choice = input("> ").strip()

    lang = "pt" if lang_choice == "1" else "en"
    texts = CLI_I18N[lang]
    print(texts["welcome"])

    print(texts["select_hq"])
    for idx, cid in enumerate(CIDADES_POOL):
        print(f"[{idx+1}] {cid['nome']}")

    while True:
        try:
            hq_idx = int(input("> ")) - 1
            if 0 <= hq_idx < len(CIDADES_POOL):
                hq_city = CIDADES_POOL[hq_idx]
                break
            print(texts["invalid_opt"])
        except ValueError:
            print(texts["invalid_opt"])

    print(texts["mode_select"])
    print(texts["mode_opt1"])
    print(texts["mode_opt2"])
    mode = input("> ").strip()

    selected_cities = []
    max_branches = len(CIDADES_POOL)

    if mode == "1":
        while True:
            try:
                qtd = int(
                    input(texts["num_branches_prompt"].format(max_b=max_branches))
                )
                if 1 <= qtd <= max_branches:
                    selected_cities = random.sample(CIDADES_POOL, qtd)
                    break
                print(texts["num_error"].format(max_b=max_branches))
            except ValueError:
                print(texts["num_error"].format(max_b=max_branches))

    elif mode == "2":
        print(texts["available_cats"])
        for k, v in CATEGORIES_MAP.items():
            print(f" [{k}] {v}")

        print(texts["select_hq"])
        for idx, cid in enumerate(CIDADES_POOL):
            print(
                f"[{idx+1}] {cid['nome']} -> Capacidade: {', '.join(cid['categories'])}"
            )

        while True:
            try:
                input_ids = input(texts["manual_prompt"])
                ids = [int(i.strip()) for i in input_ids.split(",")]
                selected_cities = [c for c in CIDADES_POOL if c["id"] in ids]
                if selected_cities:
                    break
                print(texts["invalid_opt"])
            except ValueError:
                print(texts["invalid_opt"])
    else:
        print(texts["invalid_opt"])
        return

    print(texts["generating"])
    for city in selected_cities:
        print(
            texts["branch_summary"].format(
                branch=city["nome"],
                count=len(city["categories"]),
                cats=", ".join(city["categories"]),
            )
        )

    raw_buffer = []
    id_counter = 1

    for month in range(1, 13):
        for city in selected_cities:
            for category in city["categories"]:
                weight = random.uniform(1.2, 28.5)
                cost_km = random.uniform(1.80, 5.20)

                if city["id"] == hq_city["id"]:
                    dist = 0.0
                else:
                    dist = haversine_distance(
                        city["lat"], city["lon"], hq_city["lat"], hq_city["lon"]
                    )

                disposal = np.random.choice(DISPOSAL_OPTS, p=[0.82, 0.13, 0.05])

                day = random.randint(1, 28)
                record_date = f"2025-{month:02d}-{day:02d}"

                raw_buffer.append(
                    {
                        "Disposal ID": f"WEEE-2025-{id_counter:04d}",
                        "Date": record_date,
                        "Branch": city["nome"],
                        "Category": category,
                        "Weight (Tons)": round(weight, 4),
                        "Disposal": disposal,
                        "Distance (KM)": dist,
                        "Cost/KM": round(cost_km, 2),
                        "Destination_HQ": hq_city["nome"],
                    }
                )
                id_counter += 1

    df = pd.DataFrame(raw_buffer)

    output_dir = "data/raw"
    archive_dir = "data/archive"
    os.makedirs(output_dir, exist_ok=True)

    run_housekeeping(output_dir, archive_dir, texts)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"waste_logistics_{timestamp}.parquet"
    path_file = os.path.join(output_dir, filename)

    df.to_parquet(path_file, compression="snappy", index=False)
    print(texts["success"].format(rows=len(df), path=path_file))


if __name__ == "__main__":
    main()
