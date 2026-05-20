import pydicom
import numpy as np
import pandas as pd
import cv2
import matplotlib.pyplot as plt
from pathlib import Path
from utils import descargar_datos_prueba


class ProcesadorDICOM:
    def __init__(self):
        self.ruta_datos = None
        self.ruta_salida = Path("output_procesado")
        self.ruta_salida.mkdir(exist_ok=True)
        self.df = None

    def mostrar_menu(self):
        while True:
            print("\n" + "="*75)
            print("          PROCESADOR DICOM - SELECCIÓN DE ARCHIVOS")
            print("="*75)
            print("1. Usar todos los archivos de prueba de pydicom")
            print("2. Usar mi propia carpeta de DICOM")
            print("3. Filtrar por Modalidad (CT, MR, US, etc.)")
            print("4. Salir")
            print("-" * 75)

            opcion = input("Seleccione una opción (1-4): ").strip()

            if opcion == "1":
                self.ruta_datos = descargar_datos_prueba()
                self.procesar_todos()
                break
            elif opcion == "2":
                self.seleccionar_carpeta_personal()
                break
            elif opcion == "3":
                self.filtrar_por_modalidad()
                break
            elif opcion == "4":
                print("¡Hasta pronto!")
                exit()
            else:
                print("Opción inválida.")

    def seleccionar_carpeta_personal(self):
        ruta = input("\nIngrese la ruta completa de su carpeta con archivos DICOM: ").strip()
        if not ruta:
            ruta = "data_dicom"
        
        self.ruta_datos = Path(ruta)
        if not self.ruta_datos.exists():
            print(f"La carpeta '{self.ruta_datos}' no existe.")
            return

        self.procesar_todos()

    def filtrar_por_modalidad(self):
        """Permite filtrar archivos por modalidad (CT, MR, US, etc.)"""
        self.ruta_datos = descargar_datos_prueba()
        
        print("\nModalidades disponibles en los datos de prueba:")
        print("CT, MR, US, SC, OT, RG, etc.")

        modalidad = input("Ingrese la modalidad a filtrar (ej: CT, MR, US): ").strip().upper()

        datasets = []
        for archivo in self.ruta_datos.glob("*.dcm"):
            try:
                ds = pydicom.dcmread(str(archivo), force=True)
                if getattr(ds, 'Modality', '') == modalidad:
                    datasets.append(ds)
                    print(f"{archivo.name} (Modalidad: {modalidad})")
            except:
                continue

        print(f"\nSe encontraron {len(datasets)} archivos de modalidad {modalidad}")
        if datasets:
            self.procesar_lista(datasets)
        else:
            print(f"No se encontraron archivos con modalidad {modalidad}")

    def procesar_todos(self):
        """Procesa todos los archivos en la ruta actual."""
        datasets = self.cargar_archivos()
        self.procesar_lista(datasets)

    def cargar_archivos(self):
        """Carga todos los .dcm de la carpeta actual."""
        return [pydicom.dcmread(str(f), force=True) 
                for f in self.ruta_datos.glob("*.dcm")]

    def procesar_lista(self, datasets):
        """Procesa una lista de datasets."""
        lista_meta = []
        for i, ds in enumerate(datasets):
            meta = self.extraer_metadatos(ds)
            meta['IntensidadPromedio'] = self.analizar_con_numpy(ds)
            self.procesar_con_opencv(ds, i)
            lista_meta.append(meta)

        self.df = pd.DataFrame(lista_meta)
        self.df.to_csv(self.ruta_salida / "metadatos_dicom.csv", index=False)

        print(f"\nProcesados {len(datasets)} archivos.")
        print(self.df[['FileName', 'Modality', 'IntensidadPromedio']].head())

        if datasets:
            self.mostrar_ejemplo(datasets[0])


    def extraer_metadatos(self, ds):
        return {
            'FileName': Path(getattr(ds, 'filename', 'unknown')).name,
            'PatientID': getattr(ds, 'PatientID', 'N/A'),
            'PatientName': str(getattr(ds, 'PatientName', 'N/A')),
            'StudyInstanceUID': getattr(ds, 'StudyInstanceUID', 'N/A'),
            'StudyDescription': getattr(ds, 'StudyDescription', 'N/A'),
            'StudyDate': getattr(ds, 'StudyDate', 'N/A'),
            'Modality': getattr(ds, 'Modality', 'N/A'),
            'Rows': getattr(ds, 'Rows', None),
            'Columns': getattr(ds, 'Columns', None),
        }

    def analizar_con_numpy(self, ds):
        try:
            return round(float(np.mean(ds.pixel_array)), 2) if hasattr(ds, 'pixel_array') else None
        except:
            return None

    def procesar_con_opencv(self, ds, idx: int):
        try:
            if not hasattr(ds, 'pixel_array'):
                return
            img = ds.pixel_array.astype(np.float32)
            img_norm = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)
            img_8bits = np.uint8(img_norm)

            if len(img_8bits.shape) == 3:
                if img_8bits.shape[0] == 3:
                    img_8bits = cv2.cvtColor(img_8bits.transpose(1,2,0), cv2.COLOR_RGB2GRAY)
                else:
                    img_8bits = cv2.cvtColor(img_8bits, cv2.COLOR_RGB2GRAY)

            img_eq = cv2.equalizeHist(img_8bits)
            img_edges = cv2.Canny(img_eq, 40, 120)

            nombre = f"estudio_{idx:03d}"
            cv2.imwrite(str(self.ruta_salida / f"{nombre}_equalized.png"), img_eq)
            cv2.imwrite(str(self.ruta_salida / f"{nombre}_edges.png"), img_edges)
        except:
            pass

    def mostrar_ejemplo(self, ds):
        try:
            img = ds.pixel_array
            if len(img.shape) == 3 and img.shape[0] == 3:
                img_display = cv2.cvtColor(img.transpose(1,2,0).astype(np.uint8), cv2.COLOR_RGB2GRAY)
            else:
                img_display = img.astype(np.float32)

            plt.figure(figsize=(15, 8))
            plt.subplot(2,2,1); plt.imshow(img_display, cmap='gray'); plt.title('Original'); plt.axis('off')
            plt.subplot(2,2,2); plt.imshow(cv2.normalize(img_display,None,0,255,cv2.NORM_MINMAX).astype(np.uint8), cmap='gray'); plt.title('Normalizada'); plt.axis('off')
            plt.subplot(2,2,3); plt.imshow(cv2.equalizeHist(cv2.normalize(img_display,None,0,255,cv2.NORM_MINMAX).astype(np.uint8)), cmap='gray'); plt.title('Ecualizada'); plt.axis('off')
            plt.subplot(2,2,4); plt.imshow(cv2.Canny(cv2.equalizeHist(cv2.normalize(img_display,None,0,255,cv2.NORM_MINMAX).astype(np.uint8)),40,120), cmap='gray'); plt.title('Canny'); plt.axis('off')
            plt.tight_layout()
            plt.show()
        except:
            pass


if __name__ == "__main__":
    procesador = ProcesadorDICOM()
    procesador.mostrar_menu()