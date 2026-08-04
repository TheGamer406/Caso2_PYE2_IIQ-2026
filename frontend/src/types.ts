export interface Distribucion {
  no_reincide: number;
  si_reincide: number;
  pct_no_reincide: number;
  pct_si_reincide: number;
}

export interface Exploracion {
  shape_original: [number, number];
  shape_filtrado: [number, number];
  nulos_por_columna: Record<string, number>;
  dtypes: Record<string, string>;
  distribucion_y: Distribucion;
}

export interface Condiciones {
  valores_unicos_y: number[];
  correlacion: Record<string, Record<string, number>>;
}

export interface MatrizConfusion {
  verdaderos_negativos: number;
  falsos_positivos: number;
  falsos_negativos: number;
  verdaderos_positivos: number;
}

export interface Modelo {
  filas_entrenamiento: number;
  filas_prueba: number;
  precision: number;
  matriz_confusion: MatrizConfusion;
  coeficientes: Record<string, number>;
  intercepto: number;
}

export interface ErroresRaza {
  n: number;
  falsos_positivos: number;
  falsos_negativos: number;
  pct_falsos_positivos: number | null;
  pct_falsos_negativos: number | null;
}

export interface ContrasteCompas {
  precision_compas: number;
  precision_modelo: number;
  diferencia_pp: number;
  errores_compas_por_raza: Record<string, ErroresRaza>;
  errores_modelo_por_raza: Record<string, ErroresRaza>;
}

export interface PerfilEjemplo {
  valores: Record<string, number>;
  probabilidad_no_reincidencia: number;
  probabilidad_reincidencia: number;
  prediccion: "reincide" | "no_reincide";
}

export interface AnalysisReport {
  exploracion: Exploracion;
  condiciones: Condiciones;
  modelo: Modelo;
  contraste_compas: ContrasteCompas;
  perfiles_ejemplo: Record<string, PerfilEjemplo>;
}

export interface PerfilInput {
  age: number;
  priors_count: number;
  juv_fel_count: number;
  juv_misd_count: number;
  sex_num: 0 | 1;
  cargo_grave: 0 | 1;
}

export interface PrediccionResultado {
  probabilidad_no_reincidencia: number;
  probabilidad_reincidencia: number;
  prediccion: "reincide" | "no_reincide";
}
