import zipfile
import os
from pathlib import Path

BASE_DIR = Path(r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\excel")

def extract_all_zips(base_path: Path):
    total_extracted = 0
    total_failed = 0

    # Iterate over the 8 top-level folders
    for top_folder in sorted(base_path.iterdir()):
        if not top_folder.is_dir():
            continue

        print(f"\n📁 Carpeta principal: {top_folder.name}")

        # Iterate over the 9 sub-folders inside each top folder
        for sub_folder in sorted(top_folder.iterdir()):
            if not sub_folder.is_dir():
                continue

            zip_files = list(sub_folder.glob("*.zip"))

            if not zip_files:
                print(f"  ⚠️  {sub_folder.name}: sin archivos ZIP")
                continue

            for zip_path in zip_files:
                extract_to = zip_path.parent / zip_path.stem  # Extract to a subfolder named after the zip

                try:
                    with zipfile.ZipFile(zip_path, 'r') as zf:
                        zf.extractall(extract_to)
                    print(f"  ✅ {sub_folder.name}/{zip_path.name} → extraído en '{zip_path.stem}/'")
                    total_extracted += 1
                except zipfile.BadZipFile:
                    print(f"  ❌ {sub_folder.name}/{zip_path.name}: archivo ZIP inválido o corrupto")
                    total_failed += 1
                except Exception as e:
                    print(f"  ❌ {sub_folder.name}/{zip_path.name}: error — {e}")
                    total_failed += 1

    print(f"\n{'='*50}")
    print(f"✅ ZIPs extraídos correctamente: {total_extracted}")
    print(f"❌ ZIPs con error:               {total_failed}")
    print(f"{'='*50}")

if __name__ == "__main__":
    if not BASE_DIR.exists():
        print(f"❌ No se encontró la ruta base:\n   {BASE_DIR}")
    else:
        print(f"🔍 Iniciando extracción desde:\n   {BASE_DIR}\n")
        extract_all_zips(BASE_DIR)
        print("\n🎉 ¡Proceso completado!")