# ¿Por qué se van los empleados? Dashboard de rotación de personal (IBM HR Analytics)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](URL_DE_TU_APP)

## Descripción
<!-- TODO (Elsa): escribe 2-3 párrafos con tus palabras: de qué trata el análisis, qué dataset usaste y por qué lo elegiste (puedes apoyarte en la introducción de tu Tarea 3). -->

## Captura del dashboard
![Captura del dashboard](captura.png)

## Dashboard publicado
👉 https://dashboard-rotacion-ibm-hr-mjebnzfjcfli3oxugkt4lj.streamlit.app

## Hallazgos principales
<!-- TODO: 3-5 puntos concisos, con tus palabras -->
1. De los 1.470 empleados, el 16,1% dejó la empresa (aproximadamente 16 de cada 100).
2. Quienes se fueron ganaban en promedio $4.787 al mes, frente a $6.833 de quienes se quedaron. La prueba estadística confirma que esta diferencia es real y es muy poco probable que sea casualidad.
3. Entre quienes hacen horas extra se fue el 30,5%, frente al 10,4% de quienes no las hacen. La prueba confirma que existe una relación entre las horas extra y la salida de personal, y que es muy poco probable que sea casualidad.
   
Estos hallazgos muestran asociaciones, no causas.

## Instalación y ejecución local
```bash
git clone https://github.com/elsagutierrez25/dashboard-rotacion-ibm-hr.git
cd dashboard-rotacion-ibm-hr
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Abre http://localhost:8501 en el navegador.

## Datos
IBM HR Analytics Employee Attrition & Performance (Kaggle):
https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset
Archivo incluido como `dataset.csv` (1.470 registros, 35 variables; datos ficticios).

## Autora
Elsa Rubiela Gutiérrez Barrera · Programación para el análisis de datos (203008069) · UNAD · Fecha: 06/12/2026
