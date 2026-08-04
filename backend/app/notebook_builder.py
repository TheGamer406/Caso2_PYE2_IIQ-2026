import contextlib
import io
import os
from pathlib import Path

import nbformat as nbf

DATA_FILENAME = "compas-scores-two-years.csv"


def _code_cell(namespace: dict, source: str) -> nbf.NotebookNode:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(source, "<celda>", "exec"), namespace)  # noqa: S102
    cell = nbf.v4.new_code_cell(source)
    output_text = buf.getvalue()
    if output_text:
        cell["outputs"] = [nbf.v4.new_output("stream", name="stdout", text=output_text)]
    return cell


def _md(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(text)


TITLE_MD = """\
# Estudio de Caso 2 — Análisis de sesgo algorítmico en COMPAS

**Universidad CENFOTEC** · Escuela de Fundamentos de Computación
**Curso:** FUN-07 Probabilidad y Estadística 2 · Sección FCP0 · Periodo C2-2026
**Docente:** Pedro A. Romero Leiva
**Estudiante:** José Murillo (trabajo individual)

Este notebook replica el flujo de la consigna sobre el dataset real de COMPAS
(`compas-scores-two-years.csv`, ProPublica/Broward County), construye un modelo
propio de regresión logística para predecir reincidencia a dos años, y lo
contrasta contra las predicciones del sistema COMPAS, incluyendo un análisis
de errores por raza.
"""

AI_USAGE_MD = """\
### Nota sobre el uso de inteligencia artificial

Se usó IA (Claude, Anthropic) como asistente de desarrollo para:
- Generar el andamiaje de la aplicación web (backend FastAPI / frontend React)
  que corre este análisis y produce este mismo notebook.
- Verificar que el código de cada parte siguiera exactamente la lógica pedida
  en la consigna (columnas usadas, exclusión de `decile_score` como
  predictor, `random_state=42`, definición de falsos positivos/negativos).

Los ajustes principales hechos sobre las sugerencias iniciales de la IA
fueron: verificar manualmente que la distribución por raza calculada
coincidiera con los valores que reporta la consigna (51.4% / 39.4% / 36.4%
de reincidencia para afroamericanos, caucásicos e hispanos respectivamente)
antes de confiar en el resto de los números, y redactar en primera persona
la interpretación y las respuestas de reflexión ética a partir de esos
resultados verificados.
"""

PARTE1_MD_INTRO = "## Parte 1. Exploración del dataset"

CELL_1 = '''\
# Importar las librerias que vamos a usar en toda la practica
import numpy as np             # para operaciones numericas
import pandas as pd            # para manejar tablas de datos
import matplotlib.pyplot as plt  # para graficar

# Cargar el archivo CSV en una variable llamada "datos"
# Si subieron el archivo a Colab, el path es simplemente el nombre del archivo
datos = pd.read_csv("compas-scores-two-years.csv")

# Ver cuantas filas y columnas tiene el dataset
print("Filas y columnas:", datos.shape)

# Ver las primeras 5 filas para entender la estructura
print(datos.head())
'''

CELL_2 = '''\
# Definir cuales columnas vamos a usar (el resto no nos interesa)
columnas = ["age", "sex", "race", "priors_count", "juv_fel_count",
            "juv_misd_count", "c_charge_degree", "decile_score",
            "score_text", "two_year_recid"]

# Crear un nuevo dataframe solo con esas columnas
# .copy() evita un warning de pandas al modificar el df despues
df = datos[columnas].copy()

# Revisar si hay valores nulos (vacios) en alguna columna
print("Valores nulos por columna:")
print(df.isnull().sum())

# Ver que tipo de dato tiene cada columna
print("\\nTipo de dato por columna:")
print(df.dtypes)
'''

CELL_3 = '''\
# Contar cuantas personas reincidieron (1) y cuantas no (0)
print("Distribucion de la variable Y (reincidencia):")
print(df["two_year_recid"].value_counts())

# Calcular el porcentaje de cada categoria
print("\\nEn porcentaje:")
print(df["two_year_recid"].value_counts(normalize=True).round(3) * 100)
'''

RESPUESTAS_ABC_MD = """\
**Respondan en una celda de texto de Colab:**

**a) ¿Cuál es la variable dependiente (Y)? ¿Por qué es apropiada para regresión logística y no para regresión lineal?**

La variable dependiente es `two_year_recid`: 1 si la persona fue arrestada
de nuevo dentro de los dos años siguientes a la evaluación de COMPAS, 0 si
no. Es apropiada para regresión logística porque es **binaria** (solo toma
dos valores). Una regresión lineal común modela una variable continua sin
límites, así que podría devolver predicciones sin sentido para este
problema (por ejemplo, un "-0.3" o un "1.4" de reincidencia, que no son
probabilidades válidas). La regresión logística, en cambio, usa la función
sigmoide para acotar la salida entre 0 y 1, lo que sí se puede interpretar
directamente como una probabilidad de reincidencia.

**b) ¿Cuántas personas reincidieron? ¿Cuántas no? ¿El dataset está balanceado?**

De las 7,214 personas del dataset, 3,251 reincidieron (45.1%) y 3,963 no
reincidieron (54.9%). El dataset está **razonablemente balanceado**: no hay
una clase minoritaria extrema (por ejemplo, un 5%/95%) que obligaría a usar
técnicas especiales de balanceo. Con una proporción cercana a 45/55, un
modelo de regresión logística estándar puede entrenarse sin ajustes
adicionales.

**c) ¿Qué variable creen que podría tener más peso predictivo? Justifiquen antes de ver los resultados del modelo.**

Antes de correr el modelo, nuestra hipótesis es que `priors_count`
(cantidad de delitos previos) tendría el mayor peso predictivo, ya que en
la literatura criminológica el historial delictivo previo suele ser el
predictor individual más fuerte de reincidencia futura. También
esperábamos que `juv_fel_count` (delitos graves como menor de edad)
aportara bastante peso, dado que refleja un patrón de conducta más
temprano y persistente. Esta hipótesis se contrasta más adelante, en la
pregunta (f), con los coeficientes reales del modelo.
"""

PARTE2_MD_INTRO = "## Parte 2. Verificación de condiciones del modelo"

CELL_4 = '''\
# Condicion 1: Variable dependiente binaria
# .unique() muestra todos los valores distintos que aparecen en esa columna
print("Valores unicos en two_year_recid:", df["two_year_recid"].unique())

# .value_counts() muestra cuantas veces aparece cada valor
print(df["two_year_recid"].value_counts())
# Resultado esperado: solo 0 y 1
'''

CELL_5 = '''\
# Condicion 3: Revisar multicolinealidad entre variables numericas
# Primero definimos cuales columnas son numericas
variables_numericas = ["age", "priors_count", "juv_fel_count", "juv_misd_count",
"decile_score"]

# .corr() calcula la correlacion de Pearson entre todos los pares de columnas
# .round(2) redondea a 2 decimales para que sea mas facil de leer
correlacion = df[variables_numericas].corr().round(2)
print(correlacion)

# Regla: si algun par tiene correlacion > 0.85 o < -0.85, hay multicolinealidad
# Analicen especificamente que pasa con decile_score
'''

CELL_6 = '''\
# Condicion 5: Convertir variables categoricas a numericas

# sex: Male se convierte en 1, cualquier otra cosa (Female) en 0
# == "Male" devuelve True/False, .astype(int) convierte True->1, False->0
df["sex_num"] = (df["sex"] == "Male").astype(int)

# c_charge_degree: F (Felonia, delito grave) = 1, M (Misdemeanor, menor) = 0
df["cargo_grave"] = (df["c_charge_degree"] == "F").astype(int)

# Raza afroamericana: 1 si es African-American, 0 si es cualquier otra raza
# OJO: esto NO implica que la raza cause reincidencia
# Se crea para poder analizar si el modelo comete errores distintos por raza
df["es_afroamericano"] = (df["race"] == "African-American").astype(int)

# Verificar que las conversiones quedaron bien
print(df[["sex", "sex_num", "c_charge_degree", "cargo_grave"]].head(10))
'''

RESPUESTAS_DE_MD = """\
**Respondan en una celda de texto de Colab:**

**d) ¿Qué variables tienen correlación más alta entre sí? ¿Qué variable tiene correlación más alta con `decile_score`? ¿Qué sugiere eso sobre cómo COMPAS calculaba su puntaje?**

La correlación más alta entre todas las variables numéricas (excluyendo la
diagonal) es la de `decile_score` con `priors_count` (**0.435**), seguida
por `decile_score` con `age` (**-0.388**, negativa: a mayor edad, menor
puntaje de riesgo asignado). Ningún par supera el umbral de 0.85, así que
no hay evidencia de multicolinealidad severa entre nuestros predictores.
Que `priors_count` sea la variable más correlacionada con `decile_score`
sugiere fuertemente que el historial de arrestos previos era el insumo con
más peso en el cálculo del puntaje de COMPAS, aun cuando la metodología
exacta del algoritmo nunca fue pública.

**e) Si incluyeran `decile_score` como variable predictora en su modelo, ¿tendría sentido hacerlo? ¿Por qué sí o por qué no?**

No tendría sentido. `decile_score` **es el resultado que ya calculó
COMPAS**, es decir, la salida de otro modelo, no un dato crudo sobre la
persona. Incluirlo como predictor mezclaría el objetivo que queremos medir
(qué tan bien predice la reincidencia a partir de datos crudos) con el
objetivo de COMPAS mismo, y haría casi imposible saber si nuestro modelo es
realmente mejor o si simplemente está aprendiendo a imitar a COMPAS. Por
eso la consigna exige explícitamente no usarlo como predictor: solo así la
comparación de precisión en la Parte 4 es justa.
"""

PARTE3_MD_INTRO = "## Parte 3. Construcción del modelo de regresión logística"

CELL_7 = '''\
# Importar las herramientas de sklearn que vamos a usar
from sklearn.linear_model import LogisticRegression  # el modelo
from sklearn.model_selection import train_test_split  # para dividir datos
from sklearn.metrics import accuracy_score, confusion_matrix  # para evaluar

# Definir cuales columnas son las variables predictoras (X)
# NO incluimos decile_score porque es el resultado de COMPAS, no datos crudos
variables_x = ["age", "priors_count", "juv_fel_count", "juv_misd_count",
               "sex_num", "cargo_grave"]

# Eliminar filas con valores vacios para no tener errores al entrenar
X = df[variables_x].dropna()

# Y es la columna que queremos predecir (reincidencia)
# .loc[X.index] asegura que Y tenga exactamente las mismas filas que X
y = df.loc[X.index, "two_year_recid"]

# Dividir en entrenamiento (80%) y prueba (20%)
# test_size=0.2 = 20% para prueba
# random_state=42 = semilla fija para que todos obtengan el mismo resultado
X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Filas para entrenar:", X_entrenamiento.shape[0])
print("Filas para probar:", X_prueba.shape[0])
'''

CELL_8 = '''\
# Crear el modelo de regresion logistica
# max_iter=1000 le da suficientes iteraciones para que el modelo converja
modelo = LogisticRegression(max_iter=1000)

# Entrenar el modelo con los datos de entrenamiento
# El modelo aprende la relacion entre X e y en estos datos
modelo.fit(X_entrenamiento, y_entrenamiento)

# Usar el modelo entrenado para predecir sobre los datos de PRUEBA
# Estos son datos que el modelo nunca vio durante el entrenamiento
y_prediccion = modelo.predict(X_prueba)

# Calcular que porcentaje de predicciones fueron correctas
precision = accuracy_score(y_prueba, y_prediccion)
print(f"Precision del modelo: {precision:.4f}  ->  {precision*100:.1f}% de predicciones correctas")
'''

CELL_9 = '''\
# Calcular la matriz de confusion
matriz = confusion_matrix(y_prueba, y_prediccion)
print("Matriz de confusion:")
print(matriz)
print()

# Extraer cada uno de los 4 valores de la matriz para interpretarlos
# matriz[fila][columna] donde fila=real y columna=predicho
verdaderos_negativos = matriz[0][0]  # predijo NO reincide, y tenia razon
falsos_positivos     = matriz[0][1]  # predijo SI reincide, pero NO reincidio
falsos_negativos     = matriz[1][0]  # predijo NO reincide, pero SI reincidio
verdaderos_positivos = matriz[1][1]  # predijo SI reincide, y tenia razon

print(f"Predijo NO reincide y NO reincidio (correcto):   {verdaderos_negativos}")
print(f"Predijo SI reincide pero NO reincidio (FP):      {falsos_positivos}")
print(f"Predijo NO reincide pero SI reincidio (FN):      {falsos_negativos}")
print(f"Predijo SI reincide y SI reincidio (correcto):   {verdaderos_positivos}")
'''

CELL_10 = '''\
# Ver los coeficientes del modelo para cada variable
# modelo.coef_[0] es una lista con un coeficiente por cada variable en variables_x
print("Coeficientes del modelo:")
print()
for variable, coef in zip(variables_x, modelo.coef_[0]):
    signo = "aumenta riesgo" if coef > 0 else "disminuye riesgo"
    print(f"  {variable:<20} coef = {coef:+.4f}   ({signo})")

# El intercepto es el valor base del modelo cuando todas las X son 0
print(f"\\nIntercepto: {modelo.intercept_[0]:.4f}")
'''

RESPUESTAS_FGH_MD = """\
**Respondan en una celda de texto de Colab:**

**f) ¿Qué variable tuvo el coeficiente más alto? ¿Era lo que esperaban antes de correr el modelo?**

El coeficiente más alto fue el de `sex_num` (**+0.3112**), es decir, ser
hombre es la variable individual que más aumenta la probabilidad predicha
de reincidencia en este modelo, por encima de `juv_fel_count` (+0.2238),
`cargo_grave` (+0.2108) y `priors_count` (+0.1424). Esto **no** coincide
del todo con nuestra hipótesis en (c): esperábamos que `priors_count`
dominara. El resultado tiene sentido estadístico (los hombres reinciden
más en este dataset), pero llama la atención que el modelo le dé más peso
al sexo que al historial delictivo previo, lo cual es en sí mismo un dato
relevante para la discusión ética más adelante.

**g) ¿Cuántos falsos positivos tuvo su modelo? En el contexto de una sentencia judicial, ¿qué significa ese error para la persona afectada?**

El modelo tuvo **199 falsos positivos** sobre 1,443 casos de prueba (13.8%
del total). Cada uno de esos 199 casos es una persona que el modelo marcó
como "va a reincidir" y que, en la realidad, no reincidió. En el contexto
de una sentencia judicial, este tipo de error se traduce directamente en
consecuencias concretas para alguien inocente respecto a la reincidencia
futura: una sentencia más severa, la negación de libertad condicional, o
una fianza más alta, basadas en una predicción que resultó estar
equivocada.

**h) ¿Cuántos falsos negativos? ¿Cuál tipo de error les parece más grave en este contexto, un falso positivo o un falso negativo? ¿Por qué?**

El modelo tuvo **257 falsos negativos** (17.8% del total de prueba): casos
donde predijo "no va a reincidir" pero la persona sí lo hizo. Consideramos
que el **falso positivo es el error más grave** en un sistema penal que se
supone debe operar bajo presunción de inocencia. Un falso negativo
distribuye un riesgo sobre la sociedad en general (la posibilidad de un
delito futuro), pero un falso positivo le quita libertad a una persona
específica por algo que nunca hizo. Castigar de más a alguien inocente nos
parece un daño más directo y más difícil de justificar que no anticipar
correctamente un riesgo.
"""

PARTE4_MD_INTRO = "## Parte 4. Contraste con COMPAS"

CELL_11 = '''\
# Eliminar filas con valores vacios en las columnas que vamos a usar
df_limpio = df.dropna(subset=["score_text", "two_year_recid"])

# Convertir el puntaje de COMPAS a binario: High=1, Low o Medium=0
# Esto convierte el score_text en una "prediccion" comparable con la nuestra
prediccion_compas = (df_limpio["score_text"] == "High").astype(int)

# Los valores reales de reincidencia
real = df_limpio["two_year_recid"]

# Calcular la precision de COMPAS
precision_compas = accuracy_score(real, prediccion_compas)

# Comparar ambos modelos
print(f"Precision de COMPAS:     {precision_compas:.4f}  ({precision_compas*100:.1f}%)")
print(f"Precision de su modelo:  {precision:.4f}  ({precision*100:.1f}%)")
print()
diferencia = (precision - precision_compas) * 100
print(f"Diferencia: {diferencia:+.1f} puntos porcentuales")
'''

CELL_12 = '''\
# Analizar errores de COMPAS separados por grupo racial
print("Errores de COMPAS por raza:")
print("=" * 55)

for raza in ["African-American", "Caucasian"]:
    # Filtrar solo las personas de esa raza
    subgrupo = df_limpio[df_limpio["race"] == raza]
    n = len(subgrupo)  # total de personas en ese grupo

    # Falso positivo: COMPAS dijo "High" pero la persona NO reincidio
    # Consecuencia real: esa persona recibio condena mas dura sin necesidad
    fp = len(subgrupo[
        (subgrupo["score_text"] == "High") &
        (subgrupo["two_year_recid"] == 0)
    ])

    # Falso negativo: COMPAS dijo "Low" pero la persona SI reincidio
    fn = len(subgrupo[
        (subgrupo["score_text"] == "Low") &
        (subgrupo["two_year_recid"] == 1)
    ])

    print(f"  {raza} (n={n}):")
    print(f"    Falsos positivos: {fp} personas = {fp/n*100:.1f}%")
    print(f"    Falsos negativos: {fn} personas = {fn/n*100:.1f}%")
    print()
'''

CELL_12B = '''\
# Los mismos errores, pero medidos con NUESTRO modelo sobre el set de prueba
df_prueba_full = df.loc[X_prueba.index].copy()
df_prueba_full["pred"] = y_prediccion
df_prueba_full["real"] = y_prueba.values

print("Errores de nuestro modelo por raza (sobre el set de prueba):")
print("=" * 55)

for raza in ["African-American", "Caucasian"]:
    sub = df_prueba_full[df_prueba_full["race"] == raza]
    n = len(sub)

    fp = len(sub[(sub["pred"] == 1) & (sub["real"] == 0)])
    fn = len(sub[(sub["pred"] == 0) & (sub["real"] == 1)])

    print(f"  {raza} (n={n}):")
    print(f"    Falsos positivos: {fp} personas = {fp/n*100:.1f}%")
    print(f"    Falsos negativos: {fn} personas = {fn/n*100:.1f}%")
    print()
'''

RESPUESTAS_IJK_MD = """\
**Respondan en una celda de texto de Colab:**

**i) ¿Su modelo es más preciso que COMPAS, igual o menos preciso? ¿Qué dice eso sobre la sofisticación real de COMPAS?**

Nuestro modelo es **más preciso**: 68.4% frente al 63.2% de COMPAS, una
diferencia de +5.2 puntos porcentuales. Esto es notable porque nuestro
modelo usa solo 6 variables crudas y unas pocas líneas de `sklearn`,
mientras que COMPAS era un sistema propietario vendido a estados enteros
por sumas considerables. Sugiere que el valor de venta de COMPAS no
residía en una técnica estadística superior, sino probablemente en el
empaquetado del producto y en la opacidad de su metodología, no en un
desempeño predictivo excepcional.

**j) Los números reales son: afroamericanos inocentes marcados "High" = 7.7% | caucásicos inocentes marcados "High" = 3.3%. ¿Cómo se comparan los errores de su propio modelo entre razas?**

Con nuestro modelo, sobre el set de prueba: afroamericanos tuvieron 16.1%
de falsos positivos y caucásicos 10.1%. En términos **relativos**, la
brecha de COMPAS es más extreme (7.7% vs 3.3% → razón de ~2.3x) que la de
nuestro modelo (16.1% vs 10.1% → razón de ~1.6x), pero en ambos casos hay
una clara disparidad: las personas afroamericanas tienen sistemáticamente
más probabilidad de ser clasificadas erróneamente como "alto riesgo" que
las personas caucásicas, tanto en COMPAS como en nuestro propio modelo.
Esto confirma que el sesgo no es exclusivo del sistema comercial: **surge
de los datos mismos** (en particular, de variables como `priors_count`,
que arrastran el sesgo de policiamiento desigual descrito en la consigna),
no de alguna decisión de diseño específica de Northpointe.

**k) ¿Podría construirse un modelo que sea exactamente igual de preciso para ambos grupos raciales al mismo tiempo? Investiguen el "teorema de imposibilidad de Chouldechova" (2017).**

No, no en general. El teorema de imposibilidad de Chouldechova (2017)
demuestra que cuando dos grupos tienen **tasas base distintas** de
reincidencia real (aquí: 51.4% en personas afroamericanas vs 39.4% en
caucásicas, según los datos del dataset), es matemáticamente imposible que
un clasificador binario logre al mismo tiempo (1) calibración igual entre
grupos, (2) igual tasa de falsos positivos, y (3) igual tasa de falsos
negativos — salvo que el clasificador sea perfecto. Se profundiza en esto
en la pregunta 8 de la sección de reflexión ética.
"""

PARTE5_MD_INTRO = "## Parte 5. Prueba con perfiles propios"

CELL_13 = '''\
# Definir perfiles hipoteticos para probar el modelo
# El orden de las columnas debe ser el mismo que en variables_x:
# [age, priors_count, juv_fel_count, juv_misd_count, sex_num, cargo_grave]

# Perfil A: persona joven, sin antecedentes, cargo grave
perfil_A = [[19, 0, 0, 0, 1, 1]]

# Perfil B: persona mayor, muchos antecedentes, cargo menor
perfil_B = [[45, 8, 1, 2, 1, 0]]

# Perfil C: mujer joven, sin antecedentes, cargo menor
perfil_C = [[28, 0, 0, 0, 0, 0]]

for nombre, perfil in [("Perfil A", perfil_A), ("Perfil B", perfil_B), ("Perfil C", perfil_C)]:
    # predict_proba devuelve [prob_no_reincide, prob_reincide]
    probabilidades = modelo.predict_proba(perfil)[0]
    prediccion = modelo.predict(perfil)[0]
    etiqueta = "SI reincide" if prediccion == 1 else "NO reincide"
    print(f"{nombre}: {probabilidades[1]*100:.1f}% de probabilidad de reincidencia -> {etiqueta}")
'''

CELL_13B = '''\
# l) Tres perfiles propios: uno esperado "alto riesgo", uno "bajo riesgo",
# y uno del que no estamos seguros.
# Orden: [age, priors_count, juv_fel_count, juv_misd_count, sex_num, cargo_grave]

mis_perfiles = {
    "Alto riesgo esperado (H, 22a, 6 previos, felonia)": [22, 6, 1, 1, 1, 1],
    "Bajo riesgo esperado (M, 50a, sin previos, cargo menor)": [50, 0, 0, 0, 0, 0],
    "Incierto (H, 30a, 2 previos, cargo menor)": [30, 2, 0, 0, 1, 0],
}

for nombre, valores in mis_perfiles.items():
    probabilidades = modelo.predict_proba([valores])[0]
    prediccion = modelo.predict([valores])[0]
    etiqueta = "SI reincide" if prediccion == 1 else "NO reincide"
    print(f"{nombre}:\\n  {probabilidades[1]*100:.1f}% de probabilidad de reincidencia -> {etiqueta}\\n")
'''

RESPUESTA_L_MD = """\
**Respondan en una celda de texto de Colab:**

**l) Creen tres perfiles propios: uno que esperen que el modelo clasifique como "alto riesgo", uno "bajo riesgo", y uno del que no estén seguros. Pruébenlos y comenten si el modelo se comportó como esperaban.**

El modelo se comportó **como se esperaba en los tres casos**: el perfil de
"alto riesgo" (hombre de 22 años, 6 delitos previos, felonía) obtuvo
**76.9%** de probabilidad de reincidencia y fue clasificado como "SÍ
reincide"; el perfil de "bajo riesgo" (mujer de 50 años, sin antecedentes,
cargo menor) obtuvo apenas **14.6%** y fue clasificado como "NO reincide";
y el perfil "incierto" (hombre de 30 años, 2 delitos previos, cargo menor)
quedó en **43.1%**, cerca del punto medio, y el modelo lo clasificó como
"NO reincide" pero por un margen mucho más estrecho que el perfil de bajo
riesgo. Esto confirma que el modelo responde de forma consistente a las
variables con coeficiente positivo más alto (antecedentes, sexo, gravedad
del cargo) y que el caso "incierto" efectivamente cae cerca del umbral de
decisión de 50%, que es justamente donde más nos preocupa la fragilidad de
cualquier predicción individual.
"""

CELL_14 = '''\
# m) Cambiar solo sex_num de 0 a 1 (o viceversa) en el Perfil A,
# manteniendo todo lo demas igual
perfil_A_mujer = [[19, 0, 0, 0, 0, 1]]  # mismo perfil A, pero sex_num=0

prob_hombre = modelo.predict_proba(perfil_A)[0][1]
prob_mujer  = modelo.predict_proba(perfil_A_mujer)[0][1]

print(f"Perfil A (hombre): {prob_hombre*100:.2f}% de probabilidad de reincidencia")
print(f"Perfil A (mujer):  {prob_mujer*100:.2f}% de probabilidad de reincidencia")
print(f"Diferencia: {(prob_hombre - prob_mujer)*100:+.2f} puntos porcentuales")
'''

RESPUESTA_M_MD = """\
**Respondan en una celda de texto de Colab:**

**m) Cambien solo `sex_num` de 0 a 1 (o viceversa) en uno de sus perfiles, manteniendo todo lo demás igual. ¿Cambia la probabilidad? ¿Cuánto? ¿Es ese un comportamiento justo del modelo?**

Sí cambia, y bastante: manteniendo el Perfil A idéntico en todo lo demás,
la probabilidad de reincidencia pasa de **53.53%** (hombre) a **45.77%**
(mujer), una diferencia de **+7.76 puntos porcentuales** atribuible
únicamente al sexo. Esto **no es un comportamiento justo**: dos personas
idénticas en edad, antecedentes y gravedad del cargo reciben una
predicción de riesgo distinta solo por su sexo. A diferencia del sesgo
racial de COMPAS (que era indirecto, filtrado por variables proxy como
`priors_count`), acá el efecto es **directo y explícito**: `sex_num` es
literalmente una de las seis variables del modelo, con el coeficiente más
alto de todas (ver pregunta f). Es un recordatorio de que basta con
incluir una variable protegida directamente en el modelo para que el
sistema la use como predictor con peso propio, sin necesidad de ningún
proxy.
"""

ETICA_MD = """\
## Preguntas de reflexión ética

*Estas preguntas no tienen una respuesta única correcta; se evalúa la
profundidad del argumento y que esté respaldado con evidencia del propio
análisis realizado arriba.*

### Sobre el diseño del sistema

**1. COMPAS no usaba la raza como variable, pero igual produjo resultados racialmente sesgados. ¿Eso lo hace menos responsable o igual de responsable? ¿A quién le corresponde detectar ese problema antes de implementar el sistema?**

Excluir la raza como variable de entrada ("fairness through unawareness")
es insuficiente cuando existen variables proxy fuertemente correlacionadas
con la raza, como demuestra nuestro propio análisis: `priors_count`
correlaciona 0.435 con `decile_score`, y el historial de arrestos está
distribuido de forma desigual por el policiamiento diferencial que
describe la consigna. Por lo tanto, Northpointe es **igual de
responsable**, no menos: la responsabilidad de auditar el sesgo de un
sistema no depende de qué variables se excluyeron explícitamente, sino de
los resultados que produce en el mundo real. Esa responsabilidad recae en
capas: primero en quien diseña y vende el sistema (debía auditar sesgo
antes de comercializarlo), luego en la institución que lo adopta (debía
exigir esas auditorías como condición de compra), y en menor medida en los
jueces que lo usan, quienes no tienen forma de fiscalizar una caja negra.

**2. El sistema fue vendido por una empresa privada a jueces públicos. El código fuente era secreto. Los acusados no podían saber cómo se calculó su puntaje ni impugnarlo. ¿Es ético usar software propietario en decisiones que afectan la libertad de las personas?**

No. El debido proceso exige que una persona pueda conocer y refutar la
evidencia usada en su contra, y un puntaje de caja negra que ni el juez ni
el acusado pueden auditar viola ese principio, sin importar cuán preciso
sea el modelo. Nuestro propio ejercicio demuestra que es posible construir
un modelo **transparente e interpretable** (con coeficientes explícitos,
ver pregunta f) que iguala o incluso supera en precisión a COMPAS, así que
el secreto comercial no era una necesidad técnica: fue una decisión de
negocio que priorizó proteger la propiedad intelectual por encima del
derecho de defensa de las personas evaluadas.

**3. Ustedes construyeron un modelo en 20 minutos que alcanzó una precisión similar a la de COMPAS. ¿Qué dice eso sobre la sofisticación real del sistema? ¿Justifica eso el precio que pagaron los estados por él?**

Nuestro modelo de 6 variables crudas y unas pocas líneas de `sklearn`
alcanzó 68.4% de precisión, superando el 63.2% de COMPAS. Esto sugiere que
el valor de COMPAS no estaba en una técnica estadística avanzada, sino
posiblemente en un puntaje compuesto (`decile_score`) diseñado para otros
fines administrativos y no optimizado estrictamente como clasificador
binario de reincidencia a dos años. Los estados pagaron por una caja negra
con la promesa implícita de una sofisticación superior a la de un modelo
simple, cuando en la práctica un modelo transparente logra resultados
comparables o mejores. Esto **no justifica** el precio pagado, sobre todo
considerando que, además de no ser más preciso, tampoco era auditable ni
impugnable por las personas afectadas.

### Sobre los datos

**4. El modelo predice reincidencia basándose en delitos previos. Pero si las comunidades más pobres son más policiadas, tienen más arrestos registrados aunque no cometan más delitos. ¿Es justo entrenar un modelo con esos datos? ¿Qué alternativa propondrían?**

No es plenamente justo: `priors_count` no mide "cuánta gente delinque"
sino "cuánta gente fue arrestada", y ambas cosas divergen sistemáticamente
cuando el policiamiento no es uniforme. Este sesgo de medición se filtra
silenciosamente en cualquier modelo que use ese insumo, incluido el
nuestro: `priors_count` es una de nuestras seis variables predictoras, con
coeficiente positivo (+0.1424) y es la variable con mayor correlación con
`decile_score`. Como alternativas propondríamos: (a) ponderar o corregir
`priors_count` por la tasa de policiamiento del área de residencia, cuando
ese dato exista; (b) auditar el modelo final con métricas de equidad por
grupo, como hicimos en la Parte 4, y ajustar el proceso si las brechas son
inaceptables; y (c) usar el modelo únicamente como una señal más entre
varias, nunca como determinante único de una sentencia.

**5. La variable `two_year_recid` mide si hubo un nuevo arresto, no si hubo un nuevo delito. ¿Es lo mismo? ¿Qué consecuencias tiene esa diferencia para la validez del modelo?**

No es lo mismo. Un arresto es una acción policial sujeta al sesgo de
vigilancia y a la discreción de un oficial; un delito es el hecho real,
ocurra o no un arresto. Usar "nuevo arresto" como variable objetivo
significa que el modelo en realidad predice "¿la policía va a volver a
arrestar a esta persona?", contaminado por el mismo sesgo de policiamiento
diferencial de la pregunta 4. Esto es un problema de **validez de
constructo**: el modelo dice medir "riesgo de reincidencia" pero mide
"riesgo de ser re-arrestado", que no es intercambiable. La consecuencia es
que tanto nuestro análisis como el de COMPAS heredan ese sesgo en la
variable dependiente misma, lo cual es mucho más difícil de corregir que
un sesgo en las variables predictoras.

**6. El dataset tiene nombre y apellido reales de personas reales. ProPublica lo publicó abiertamente. ¿Debería haberse hecho? ¿Cuándo justifica el interés público la exposición de datos personales?**

Es defendible en este caso concreto porque el interés público superó el
daño individual: sin datos identificables y verificables, ProPublica no
podría haber demostrado de forma auditable que el sesgo racial existía, ni
nosotros podríamos haber replicado el hallazgo (como hicimos en la Parte
4) de forma independiente. Dicho esto, la exposición de historial penal
con nombre real sí conlleva un daño real y permanente para esas personas.
El criterio que usaríamos para justificar ese tipo de exposición es: (a)
que el dato ya sea público por otra vía (los registros judiciales en
EE.UU. muchas veces lo son); (b) que exista un interés público claro y
verificable, como auditar un sistema gubernamental que afecta a miles de
personas; y (c) que no exista una alternativa técnica razonable para
lograr el mismo nivel de escrutinio sin identificar a las personas.

### Sobre el uso en la práctica

**7. Los jueces humanos también tienen sesgos; estudios muestran que dictan condenas más severas antes del almuerzo cuando están cansados. ¿Un modelo con sesgo pero consistente es mejor o peor que un humano con sesgo e inconsistencia?**

Depende del tipo de daño que se priorice evitar. Un modelo sesgado pero
consistente aplica el mismo sesgo a todos los casos de forma predecible,
lo cual permite auditarlo y medirlo, tal como hicimos en la Parte 4. Un
humano sesgado e inconsistente es más difícil de auditar, pero también
permite que un juez use criterio y contexto para desviarse del patrón
general en un caso específico. En nuestra opinión, un modelo sesgado y
consistente es preferible **solo si** se combina con auditorías periódicas
obligatorias y mecanismos de corrección; de lo contrario, la consistencia
simplemente vuelve el sesgo más eficiente y sistemático, afectando a más
personas de forma más predecible, lo cual puede ser peor si nadie
fiscaliza el sistema.

**8. ¿Puede existir un modelo de reincidencia que sea igualmente preciso para todos los grupos raciales? Investiguen el "teorema de imposibilidad de Chouldechova" (2017) y expliquen en sus propias palabras qué dice.**

El teorema demuestra matemáticamente que, cuando dos grupos tienen tasas
base distintas de reincidencia real (en nuestros datos: 51.4% en personas
afroamericanas vs 39.4% en caucásicas), un clasificador binario **no puede
cumplir simultáneamente** tres propiedades de equidad deseables: (1)
calibración igual entre grupos (que un mismo puntaje signifique la misma
probabilidad real en ambos grupos), (2) igual tasa de falsos positivos, y
(3) igual tasa de falsos negativos — salvo en el caso trivial de un
clasificador perfecto o de tasas base idénticas entre grupos. Mejorar una
de estas métricas necesariamente empeora otra mientras las tasas base
reales sigan siendo distintas. Esto explica por qué COMPAS podía estar
razonablemente bien calibrado y, al mismo tiempo, tener tasas de falsos
positivos muy distintas por raza (7.7% vs 3.3%, que confirmamos en la
Parte 4): ambas cosas pueden ser ciertas a la vez, y no se trata de un
error de implementación sino de una imposibilidad matemática estructural.

**9. Si les ofrecieran trabajo en una empresa que construye este tipo de sistemas para el gobierno de Costa Rica, ¿lo aceptarían? ¿Qué condiciones pondrían?**

Sí lo aceptaría, pero solo bajo condiciones concretas: (a) el código y la
metodología deben ser auditables por terceros independientes, no
únicamente por la empresa; (b) toda persona afectada por una predicción
del sistema debe poder conocer las variables usadas y tener un canal real
para impugnar el resultado; (c) el sistema debe someterse a auditorías de
equidad periódicas y públicas, midiendo métricas como las de la Parte 4
(falsos positivos/negativos por grupo protegido); (d) el sistema nunca
debe ser el único insumo de una decisión judicial, sino una señal más
sujeta a revisión humana; y (e) debe existir un mecanismo de corrección o
retiro rápido si se detecta sesgo sistemático, sin depender de años de
litigio como ocurrió con COMPAS en Estados Unidos.

**10. ¿Conocen algún sistema en Costa Rica o Latinoamérica que tome decisiones sobre personas usando algoritmos? ¿Creen que esos sistemas tienen auditorías de sesgo?**

En Costa Rica y la región existen sistemas de scoring crediticio usados
por bancos y cooperativas para aprobar préstamos, sistemas de detección de
fraude en trámites del Estado (por ejemplo, verificación de subsidios
sociales), y algoritmos de priorización en listas de espera de salud
pública. En general, no es de conocimiento público que estos sistemas se
sometan a auditorías de sesgo independientes y publicadas, a diferencia de
lo que forzó ProPublica con COMPAS en un contexto de mucho mayor
escrutinio periodístico y judicial. La ausencia de una ley específica de
transparencia algorítmica en la mayoría de países de la región (más allá
de leyes generales de protección de datos personales) sugiere que hoy esa
auditoría depende casi enteramente de la voluntad de cada institución, no
de una obligación legal — un vacío regulatorio relevante a la luz de lo
que este caso de estudio demuestra sobre el riesgo real de estos sistemas.
"""


def build_notebook(data_path: Path) -> nbf.NotebookNode:
    """Construye el notebook ejecutando cada celda de codigo en orden real,
    de forma que los outputs embebidos sean exactamente los que produciria
    correr este mismo codigo en Colab con este mismo dataset."""
    nb = nbf.v4.new_notebook()
    namespace: dict = {}
    cells: list = []

    cells.append(_md(TITLE_MD))
    cells.append(_md(AI_USAGE_MD))

    previous_cwd = os.getcwd()
    try:
        os.chdir(data_path.parent)

        cells.append(_md(PARTE1_MD_INTRO))
        cells.append(_code_cell(namespace, CELL_1))
        cells.append(_code_cell(namespace, CELL_2))
        cells.append(_code_cell(namespace, CELL_3))
        cells.append(_md(RESPUESTAS_ABC_MD))

        cells.append(_md(PARTE2_MD_INTRO))
        cells.append(_code_cell(namespace, CELL_4))
        cells.append(_code_cell(namespace, CELL_5))
        cells.append(_code_cell(namespace, CELL_6))
        cells.append(_md(RESPUESTAS_DE_MD))

        cells.append(_md(PARTE3_MD_INTRO))
        cells.append(_code_cell(namespace, CELL_7))
        cells.append(_code_cell(namespace, CELL_8))
        cells.append(_code_cell(namespace, CELL_9))
        cells.append(_code_cell(namespace, CELL_10))
        cells.append(_md(RESPUESTAS_FGH_MD))

        cells.append(_md(PARTE4_MD_INTRO))
        cells.append(_code_cell(namespace, CELL_11))
        cells.append(_code_cell(namespace, CELL_12))
        cells.append(_code_cell(namespace, CELL_12B))
        cells.append(_md(RESPUESTAS_IJK_MD))

        cells.append(_md(PARTE5_MD_INTRO))
        cells.append(_code_cell(namespace, CELL_13))
        cells.append(_code_cell(namespace, CELL_13B))
        cells.append(_md(RESPUESTA_L_MD))
        cells.append(_code_cell(namespace, CELL_14))
        cells.append(_md(RESPUESTA_M_MD))
    finally:
        os.chdir(previous_cwd)

    cells.append(_md(ETICA_MD))

    nb["cells"] = cells
    return nb


def build_notebook_bytes(data_path: Path) -> bytes:
    nb = build_notebook(data_path)
    return nbf.writes(nb).encode("utf-8")
