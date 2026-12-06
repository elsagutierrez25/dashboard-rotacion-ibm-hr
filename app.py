from pathlib import Path

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Rotación de personal – IBM HR", layout="wide")
sns.set_theme(style="whitegrid")

SE_FUE, SE_QUEDO = "Se fue", "Se quedó"
CON_EXTRA, SIN_EXTRA = "Con horas extra", "Sin horas extra"

# Colores: verde/naranja = quedó/se fue. Azul/gris = con/sin horas extra (para no confundirlos).
PALETA = {SE_QUEDO: "#66c2a5", SE_FUE: "#fc8d62"}
PALETA_EXTRA = {CON_EXTRA: "#3b6ea5", SIN_EXTRA: "#b5bcc6"}

DEPARTAMENTOS = {"Human Resources": "Recursos Humanos",
                 "Research & Development": "Investigación y Desarrollo",
                 "Sales": "Ventas"}
CARGOS = {"Sales Executive": "Ejecutivo de ventas",
          "Research Scientist": "Científico investigador",
          "Laboratory Technician": "Técnico de laboratorio",
          "Manufacturing Director": "Director de manufactura",
          "Healthcare Representative": "Representante de salud",
          "Manager": "Gerente",
          "Sales Representative": "Representante de ventas",
          "Research Director": "Director de investigación",
          "Human Resources": "Recursos humanos"}


def n(x, dec=0):
    """Formato en español: punto para miles y coma para decimales (6.503 / 16,1)."""
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def cargar():
    d = pd.read_csv(Path(__file__).parent / "dataset.csv")
    d["Rotación"] = d["Attrition"].map({"Yes": SE_FUE, "No": SE_QUEDO})
    d["Horas extra"] = d["OverTime"].map({"Yes": CON_EXTRA, "No": SIN_EXTRA})
    d["Se fue (0/1)"] = (d["Attrition"] == "Yes").astype(int)
    d["Grupo de edad"] = pd.cut(d["Age"], [17, 29, 39, 49, 60],
                                labels=["18-29", "30-39", "40-49", "50-60"])
    d["Departamento"] = d["Department"].map(DEPARTAMENTOS)
    d["Cargo"] = d["JobRole"].map(CARGOS)
    return d


try:
    df = cargar()
except FileNotFoundError:
    st.error("No se encontró el archivo dataset.csv. Verifica que esté en la misma carpeta que app.py.")
    st.stop()

st.title("¿Por qué se van los empleados? Rotación de personal en IBM")
st.caption("Dashboard interactivo basado en el análisis exploratorio de la Tarea 3 · "
           "Dataset: IBM HR Analytics Employee Attrition & Performance (1.470 empleados, datos ficticios).")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Filtros")
    st.caption("Los filtros se aplican a las pestañas «Exploración de datos» y «Visualizaciones». "
               "La validación estadística y los hallazgos usan a todos los empleados.")
    deptos = sorted(df["Departamento"].unique())
    sel_deptos = st.multiselect("Departamento", deptos, default=deptos)
    sel_extra = st.selectbox("Horas extra", ["Todos", CON_EXTRA, SIN_EXTRA])
    ing_min, ing_max = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    rango = st.slider("Ingreso mensual (USD)", ing_min, ing_max, (ing_min, ing_max),
                      step=100, format="$%d")

dff = df[df["Departamento"].isin(sel_deptos) & df["MonthlyIncome"].between(*rango)]
if sel_extra != "Todos":
    dff = dff[dff["Horas extra"] == sel_extra]

with st.sidebar:
    st.metric("Empleados mostrados", f"{n(len(dff))} de {n(len(df))}")

if 0 < len(dff) < 30:
    st.warning(f"Con estos filtros queda{'n' if len(dff) > 1 else ''} solo {len(dff)} "
               f"empleado{'s' if len(dff) > 1 else ''}. Con tan pocos datos, "
               "los porcentajes y promedios pueden no ser confiables.")

tab1, tab2, tab3, tab4 = st.tabs(["Exploración de datos", "Visualizaciones",
                                  "Validación estadística", "Hallazgos"])

# ---------------- Exploración ----------------
with tab1:
    st.header("Exploración de datos")
    if dff.empty:
        st.warning("No hay empleados con estos filtros. Amplía la selección en el panel izquierdo.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Empleados", n(len(dff)))
        c2.metric("Ingreso mensual promedio", f"${n(dff['MonthlyIncome'].mean())}")
        c3.metric("Variación típica del ingreso (desv. estándar)",
                  f"${n(dff['MonthlyIncome'].std())}" if len(dff) > 1 else "N/A")
        c4.metric("Porcentaje que se fue", f"{n(dff['Se fue (0/1)'].mean() * 100, 1)}%")
        cols = ["Age", "Departamento", "Cargo", "MonthlyIncome", "YearsAtCompany",
                "Horas extra", "Rotación"]
        st.dataframe(
            dff[cols], width="stretch", hide_index=True,
            column_config={
                "Age": st.column_config.NumberColumn("Edad"),
                "MonthlyIncome": st.column_config.NumberColumn("Ingreso mensual (USD)", format="$%d"),
                "YearsAtCompany": st.column_config.NumberColumn("Años en la empresa"),
            })

# ---------------- Visualizaciones ----------------
with tab2:
    st.header("Visualizaciones")
    if dff.empty:
        st.warning("No hay empleados con estos filtros.")
    else:
        a, b = st.columns(2)
        with a:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            sns.boxplot(data=dff, x="Rotación", y="MonthlyIncome", order=[SE_QUEDO, SE_FUE],
                        hue="Rotación", hue_order=[SE_QUEDO, SE_FUE], palette=PALETA,
                        legend=False, ax=ax)
            ax.set_title("Ingreso mensual: quienes se quedaron y quienes se fueron")
            ax.set_xlabel(""); ax.set_ylabel("Ingreso mensual (USD)")
            st.pyplot(fig)
            st.caption("Cómo leerlo: la línea del centro de cada caja es el ingreso típico del grupo, "
                       "y la caja reúne a la mitad de las personas.")
        with b:
            tasa = (dff.groupby(["Departamento", "Horas extra"])["Se fue (0/1)"].mean().mul(100)
                    .rename("Porcentaje que se fue").reset_index())
            fig, ax = plt.subplots(figsize=(6, 4.5))
            sns.barplot(data=tasa, x="Departamento", y="Porcentaje que se fue", hue="Horas extra",
                        hue_order=[CON_EXTRA, SIN_EXTRA], palette=PALETA_EXTRA, ax=ax)
            for c in ax.containers:
                ax.bar_label(c, labels=[f"{n(v.get_height(), 1)}%" for v in c], padding=2, fontsize=8)
            ax.set_title("¿Se van más quienes hacen horas extra?")
            ax.set_xlabel("Departamento"); ax.set_ylabel("Porcentaje que se fue (%)")
            plt.xticks(rotation=10)
            st.pyplot(fig)
            st.caption("Cómo leerlo: cada barra indica, de cada 100 empleados, cuántos se fueron. "
                       "Si eliges «Con horas extra» o «Sin horas extra» en el filtro, solo verás un color.")
        a, b = st.columns(2)
        with a:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            for grupo in [SE_QUEDO, SE_FUE]:
                sub = dff[dff["Rotación"] == grupo]
                ax.scatter(sub["Age"], sub["MonthlyIncome"], s=sub["YearsAtCompany"] * 6 + 10,
                           alpha=0.6, color=PALETA[grupo], label=grupo)
            ax.set_title("Edad e ingreso de cada empleado")
            ax.set_xlabel("Edad (años)"); ax.set_ylabel("Ingreso mensual (USD)")
            ax.legend(title="", loc="upper left", fontsize=9)
            st.pyplot(fig)
            st.caption("Cómo leerlo: cada punto es un empleado; los puntos más grandes llevan más años en la empresa.")
        with b:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            sns.violinplot(data=dff, x="Grupo de edad", y="MonthlyIncome", hue="Grupo de edad",
                           palette="viridis", legend=False, inner="quartile", cut=0, ax=ax)
            ax.set_title("Ingreso mensual según el grupo de edad")
            ax.set_xlabel("Grupo de edad (años)"); ax.set_ylabel("Ingreso mensual (USD)")
            st.pyplot(fig)
            st.caption("Cómo leerlo: cuanto más ancha es la forma, más empleados ganan ese valor.")
        a, b = st.columns(2)
        with a:
            nivel = dff.groupby("JobLevel")["MonthlyIncome"].mean().reset_index()
            fig, ax = plt.subplots(figsize=(6, 4.5))
            sns.barplot(data=nivel, x="JobLevel", y="MonthlyIncome", color="#7f8fa9", ax=ax)
            for c in ax.containers:
                ax.bar_label(c, labels=[f"${n(v.get_height())}" for v in c], padding=2, fontsize=8)
            ax.set_title("Ingreso mensual promedio según el nivel del cargo")
            ax.set_xlabel("Nivel del cargo (1 = más bajo, 5 = más alto)")
            ax.set_ylabel("Ingreso mensual promedio (USD)")
            st.pyplot(fig)
            st.caption("Cómo leerlo: cada barra es el ingreso promedio de las personas de ese nivel. "
                       "A mayor nivel del cargo, mayor ingreso.")

# ---------------- Validación estadística ----------------
with tab3:
    st.header("Validación estadística")
    st.caption("Estas pruebas usan a todos los empleados, sin los filtros del panel izquierdo.")

    st.subheader("1. ¿Ganan distinto quienes se van y quienes se quedan?")
    g_si = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
    g_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
    _, p_t = stats.ttest_ind(g_si, g_no, equal_var=False)
    c1, c2 = st.columns(2)
    c1.metric("Ingreso promedio de quienes se fueron", f"${n(g_si.mean())}")
    c2.metric("Ingreso promedio de quienes se quedaron", f"${n(g_no.mean())}")
    if p_t < 0.05:
        st.success("Sí. La diferencia es tan grande que es muy poco probable que se deba a la casualidad. "
                   "Esto no demuestra que el sueldo sea la causa de la salida: solo muestra que ambas cosas "
                   "suelen ir juntas.")
    else:
        st.info("La diferencia es pequeña y podría deberse al azar.")

    st.subheader("2. ¿Se van más quienes hacen horas extra?")
    tabla = pd.crosstab(df["OverTime"], df["Attrition"])
    _, p_c, _, _ = stats.chi2_contingency(tabla)
    pct = df.groupby("OverTime")["Se fue (0/1)"].mean() * 100
    c1, c2 = st.columns(2)
    c1.metric("Se fue, con horas extra", f"{n(pct['Yes'], 1)}%")
    c2.metric("Se fue, sin horas extra", f"{n(pct['No'], 1)}%")
    if p_c < 0.05:
        st.success("Sí. Hay una relación clara entre hacer horas extra y haberse ido de la empresa; "
                   "es muy poco probable que sea casualidad. Aun así, no sabemos si las horas extra son "
                   "la razón: pueden influir también la carga de trabajo, el cargo o el salario.")
    else:
        st.info("No hay evidencia suficiente de que las horas extra y la salida estén relacionadas.")


# ---------------- Hallazgos ----------------
with tab4:
    st.header("Hallazgos")
    # Narrativa redactada por la estudiante
    st.markdown("""
### ¿Qué analicé?
En este trabajo analicé información de 1.470 empleados de una empresa ficticia, teniendo en cuenta aspectos como sus ingresos, edad, tiempo que llevan trabajando en la empresa y las horas extra que realizan. Lo que buscaba era identificar qué características diferencian a los empleados que dejaron la empresa de aquellos que todavía permanecen en ella.

### ¿Qué encontré?
Uno de los resultados que más llamó mi atención fue la diferencia en los ingresos: las personas que dejaron la empresa ganaban en promedio $4.787, mientras que quienes se quedaron recibían $6.833. También encontré diferencias en la edad y la antigüedad, pues quienes se fueron tenían una edad promedio de 33,6 años y llevaban 5,1 años en la empresa, frente a 37,6 años y 7,4 años de quienes permanecieron. Otro dato que me pareció importante fue el de las horas extra: el 30,5 % de quienes las realizaban dejó la empresa, mientras que entre quienes no las hacían la cifra fue del 10,4 %.

### ¿Qué significa?
Estos resultados permiten identificar algunas situaciones que vale la pena revisar. En cuanto a los ingresos, la diferencia podría estar relacionada con el nivel de los cargos que ocupaban las personas que se retiraron y no solamente con el salario que recibían. Por otro lado, el hecho de que los empleados que dejaron la empresa fueran más jóvenes y llevaran menos tiempo trabajando allí podría indicar que las personas que están comenzando su trayectoria laboral dentro de la organización necesitan mayor acompañamiento. En el caso de las horas extra, la diferencia entre los dos grupos llama bastante la atención y podría estar relacionada con las cargas de trabajo o las condiciones laborales. Sin embargo, estos datos muestran relaciones entre características, pero no permiten asegurar que alguna de ellas sea la causa directa de la salida de los empleados.

### ¿Qué se recomendaría?
A partir de estos resultados, considero que la empresa podría comenzar revisando la distribución de las horas extra, especialmente en el departamento de Research & Development, donde la diferencia entre quienes las realizan y quienes no es bastante marcada: pasa del 8,6 % al 27,3 %. Sería conveniente revisar cómo se están distribuyendo las tareas en este departamento y si es necesario ajustar las cargas de trabajo. También, teniendo en cuenta que los empleados que se retiraron tenían menores ingresos, la empresa podría revisar las condiciones salariales y los niveles de los cargos para identificar posibles diferencias. Finalmente, como las personas que dejaron la empresa eran más jóvenes y tenían menor antigüedad, se podrían implementar estrategias de acompañamiento, capacitación y seguimiento durante sus primeros años de trabajo. Considero que estas acciones ayudarían a identificar dificultades a tiempo y a mejorar las condiciones para que los empleados quieran permanecer en la organización.
""")
    st.markdown("""
### Ingreso y nivel del cargo
Al revisar los ingresos mensuales y el nivel de los cargos, encontré que existe una relación bastante marcada entre ambos, con una correlación de 0,95. En general, los empleados que ocupan cargos de mayor nivel también suelen tener ingresos más altos. Esto permite observar que la posición que ocupa una persona dentro de la empresa está relacionada con su salario, aunque no significa que sea el único aspecto que influye. También es importante tener en cuenta factores como la experiencia y el tiempo que lleva trabajando en la organización. Por eso, sería conveniente que la empresa compare los salarios de empleados que tienen cargos del mismo nivel, teniendo en cuenta su experiencia y antigüedad, para identificar posibles diferencias y evaluar si las condiciones de pago son justas.
""")
    # Dos gráficos para ilustrar los hallazgos
    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(5.5, 4))
        p = df.groupby("Horas extra")["Se fue (0/1)"].mean().mul(100).reindex([CON_EXTRA, SIN_EXTRA])
        sns.barplot(x=p.index, y=p.values, hue=p.index, palette=PALETA_EXTRA, legend=False, ax=ax)
        for c in ax.containers:
            ax.bar_label(c, labels=[f"{n(v.get_height(), 1)}%" for v in c], padding=2)
        ax.set_title("De cada 100 empleados, ¿cuántos se fueron?")
        ax.set_xlabel(""); ax.set_ylabel("Porcentaje que se fue (%)")
        st.pyplot(fig)
        st.caption("Cómo leerlo: comparamos a quienes hacían horas extra con quienes no las hacían.")
    with b:
        fig, ax = plt.subplots(figsize=(5.5, 4))
        m = df.groupby("Rotación")["MonthlyIncome"].mean()
        sns.barplot(x=m.index, y=m.values, order=[SE_QUEDO, SE_FUE], hue=m.index,
                    hue_order=[SE_QUEDO, SE_FUE], palette=PALETA, legend=False, ax=ax)
        for c in ax.containers:
            ax.bar_label(c, labels=[f"${n(v.get_height())}" for v in c], padding=2)
        ax.set_title("Ingreso mensual promedio")
        ax.set_xlabel(""); ax.set_ylabel("USD")
        st.pyplot(fig)
        st.caption("Cómo leerlo: cada barra es el ingreso promedio de quienes se quedaron y de quienes se fueron.")
