import os
import zipfile
import requests
from pathlib import Path


def descargar_datos_prueba():
    """Descarga y descomprime los datos de prueba de pydicom."""
    url = "https://github.com/pydicom/pydicom-data/archive/refs/heads/master.zip"
    zip_path = Path("pydicom_data.zip")
    extract_path = Path("data_dicom")

    if extract_path.exists() and len(list(extract_path.glob("**/*.dcm"))) > 0:
        print("Datos DICOM ya existen. Saltando descarga.")
        return extract_path

    print("Descargando datos de prueba de pydicom...")
    response = requests.get(url, stream=True)
    with open(zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print("Descomprimiendo archivo...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall("temp_data")

    # Mover los archivos DICOM a la carpeta final
    source_dir = Path("temp_data/pydicom-data-master/data_store/data")
    if source_dir.exists():
        extract_path.mkdir(exist_ok=True)
        for item in source_dir.glob("**/*"):
            if item.is_file() and item.suffix.lower() == '.dcm':
                dest = extract_path / item.name
                dest.write_bytes(item.read_bytes())

    # Limpiar archivos temporales
    if zip_path.exists():
        zip_path.unlink()
    if Path("temp_data").exists():
        import shutil
        shutil.rmtree("temp_data")

    print(f"Datos DICOM descargados y listos en: {extract_path}")
    return extract_path