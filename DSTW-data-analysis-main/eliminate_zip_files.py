from pathlib import Path

BASE_DIR = Path(r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\excel")

def delete_all_zips(base_path: Path):
    total_deleted = 0

    for zip_path in base_path.rglob("*.zip"):
        try:
            zip_path.unlink()
            print(f"🗑️  Eliminado: {zip_path.relative_to(base_path)}")
            total_deleted += 1
        except Exception as e:
            print(f"❌ Error al eliminar {zip_path.name}: {e}")

    print(f"\n{'='*50}")
    print(f"🗑️  Total ZIPs eliminados: {total_deleted}")
    print(f"{'='*50}")

if __name__ == "__main__":
    if not BASE_DIR.exists():
        print(f"❌ No se encontró la ruta base:\n   {BASE_DIR}")
    else:
        print(f"🔍 Buscando ZIPs en:\n   {BASE_DIR}\n")
        delete_all_zips(BASE_DIR)
        print("\n🎉 ¡Proceso completado!")