# Procesador DICOM - Taller 3 Informática 2 - Bioingeniería.

Autor: Tomás Leonardo Becerra Ramírez
Asignatura: Informática II / Bioingeniería
Fecha: Mayo 2026

## 1. Descripción del Proyecto

Este proyecto consiste en una aplicación en Python que permite **automatizar la lectura, extracción y análisis de archivos DICOM**, el estándar internacional para imágenes médicas. 

La aplicación es capaz de:
- Cargar múltiples archivos DICOM desde un directorio.
- Extraer metadatos relevantes (PatientID, PatientName, StudyDescription, Modality, etc.).
- Realizar análisis numérico con NumPy (intensidad promedio).
- Procesar las imágenes médicas usando OpenCV (normalización, ecualización de histograma y detección de bordes con Canny).
- Generar un DataFrame con Pandas y guardar imágenes procesadas.

El objetivo es simular parte del flujo de trabajo de un sistema **PACS** (Picture Archiving and Communication System) utilizando herramientas de software libre.

---

## 2. DICOM y HL7: Importancia en la Interoperabilidad en Salud

**DICOM** (*Digital Imaging and Communications in Medicine*) es el estándar global para el almacenamiento, transmisión y visualización de **imágenes médicas** (radiografías, tomografías, resonancias, etc.). Permite que equipos de diferentes fabricantes puedan intercambiar imágenes sin pérdida de información.

**HL7** (*Health Level Seven*) es el estándar para el intercambio de **información clínica textual** (historias clínicas, resultados de laboratorio, informes, citas, etc.).

### Diferencias Conceptuales:

| Aspecto              | DICOM                              | HL7                                      |
|----------------------|------------------------------------|------------------------------------------|
| Enfoque principal    | Imágenes médicas                   | Datos clínicos y administrativos         |
| Tipo de información  | Imágenes + metadatos técnicos      | Textos estructurados                     |
| Uso principal        | Radiología, Cardiología, Oncología | Sistemas HIS, RIS, Laboratorios          |
| Interoperabilidad    | Entre modalidades de imagen        | Entre sistemas de información clínica    |

Ambos estándares son **cruciales** para la interoperabilidad porque permiten que diferentes hospitales, equipos y software puedan compartir información de forma segura y estandarizada, mejorando la calidad del diagnóstico y reduciendo errores.

---

## 3. Ventajas y Limitaciones del Procesamiento con OpenCV

### Ecualización de Histograma

**Ventajas:**
- Mejora significativamente el contraste en imágenes con bajo rango dinámico.
- Útil en radiografías y tomografías donde hay áreas muy claras y muy oscuras.
- Ayuda a resaltar detalles sutiles en tejidos blandos.

**Limitaciones:**
- Puede aumentar el ruido presente en la imagen.
- En imágenes ya contrastadas (como algunas TC) puede generar artefactos.
- No distingue entre ruido y señal útil.

**Escenarios recomendados:**
- Preprocesamiento de radiografías de tórax o mamografías.
- Mejora visual para detección manual de lesiones.

**Escenarios no recomendados:**
- Imágenes con alto ruido (RM de baja calidad).

---

### Detección de Bordes con Canny

**Ventajas:**
- Resalta eficientemente los contornos de estructuras anatómicas (huesos, órganos, vasos).
- Útil como paso previo a segmentación automática.
- Algoritmo rápido y ampliamente estudiado.

**Limitaciones:**
- Muy sensible al ruido → genera muchos falsos bordes en imágenes médicas.
- No distingue entre bordes clínicamente relevantes y artefactos.
- Requiere ajuste cuidadoso de umbrales.

**Escenarios recomendados:**
- Preprocesamiento para segmentación de huesos o pulmones.
- Apoyo visual en educación médica.

**Escenarios no recomendados:**
- Imágenes con mucho ruido o baja resolución sin filtrado previo.

---

## 4. Dificultades Encontradas y Reflexión

### Dificultades encontradas:
- Algunos archivos DICOM no contienen datos de píxeles (`pixel_array`) (ej. reportes SR).
- Variabilidad en la profundidad de bits (12 y 16 bits) → necesaria normalización.
- Imágenes RGB vs Grayscale → requiere conversión adecuada.
- Tags faltantes por anonimización de datos.
- Manejo de errores al leer archivos corruptos o no-DICOM.

### Importancia de Python en el análisis de datos médicos:

Python se ha convertido en una herramienta fundamental en bioingeniería y salud digital gracias a:
- Librerías potentes y gratuitas (`pydicom`, `opencv`, `numpy`, `pandas`).
- Facilidad para crear pipelines automatizados.
- Gran comunidad y soporte en investigación.
- Posibilidad de integrar procesamiento de imágenes, machine learning y visualización en un solo ecosistema.

El uso de herramientas de **software libre** permite democratizar el acceso a tecnologías avanzadas en países en desarrollo y fomenta la investigación reproducible.

---

## Requisitos para Ejecutar el Código

### 1. Crear entorno virtual (recomendado)

```bash
python -m venv venv
source venv/bin/activate     # Linux/Mac
# venv\Scripts\activate      # Windows
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Ejecutar el script principal

```bash
python procesador_dicom.py
```