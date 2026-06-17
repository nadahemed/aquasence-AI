import json
import sys

notebooks = [
    "notebooks/04_dl_mlp.ipynb",
    "notebooks/04_dl_advanced.ipynb",
    "notebooks/04_dl_tuning_export.ipynb"
]

colab_cell = {
 "cell_type": "code",
 "execution_count": None,
 "metadata": {},
 "outputs": [],
 "source": [
  "# --- Configuration Google Colab ---\n",
  "import sys\n",
  "import os\n",
  "\n",
  "if 'google.colab' in sys.modules:\n",
  "    from google.colab import drive\n",
  "    drive.mount('/content/drive')\n",
  "    \n",
  "    # Ajustez le chemin vers le dossier contenant vos notebooks si besoin\n",
  "    PROJECT_DRIVE_PATH = '/content/drive/MyDrive/aquasense-ai/notebooks'\n",
  "    if os.path.exists(PROJECT_DRIVE_PATH):\n",
  "        os.chdir(PROJECT_DRIVE_PATH)\n",
  "        print(f\"Colab : Dossier courant changé vers {os.getcwd()}\")\n",
  "    else:\n",
  "        print(f\"Colab : Dossier {PROJECT_DRIVE_PATH} introuvable. Veuillez ajuster le chemin.\")\n",
  "else:\n",
  "    print(\"Environnement local détecté.\")\n",
  "# ----------------------------------\n"
 ]
}

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = json.load(f)
    
    # Check if we already inserted it to avoid duplicates
    has_colab = False
    for cell in nb["cells"]:
        if cell["cell_type"] == "code" and len(cell["source"]) > 0:
            if "Configuration Google Colab" in cell["source"][0]:
                has_colab = True
                break
                
    if not has_colab:
        # Insert after the first markdown cell
        nb["cells"].insert(1, colab_cell)
        with open(nb_path, "w", encoding="utf-8") as f:
            json.dump(nb, f, indent=1)
        print(f"Added Colab configuration to {nb_path}")
    else:
        print(f"Colab configuration already present in {nb_path}")
