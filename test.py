import os
import pandas as pd
import glob

# --- CONFIGURACIÓN ---
COL_RUC_EXCEL = 'RUC'         
COL_CODIGO_EXCEL = 'Código'   

# Nuevas columnas
COL_SI_NO = 'Afiliación encontrada en AUDIO'
COL_DETALLE = 'resultados_transcripciones'

def clean_value(val):
    """Limpieza estándar para asegurar match."""
    if pd.isna(val):
        return ""
    val_str = str(val).strip()
    if val_str.endswith('.0'):
        val_str = val_str[:-2]
    return val_str

def parse_analysis_line(file_path):
    """Lee el TXT y busca la línea de análisis."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if "|" in line and "RUC:" in line and "COMERCIO:" in line:
                parts = line.split('|')
                data = {'veredicto': parts[0].strip()}
                
                for part in parts:
                    if "RUC:" in part:
                        data['ruc'] = part.split(':')[1].strip()
                    elif "COMERCIO:" in part:
                        data['comercio'] = part.split(':')[1].strip()
                return data
        return None
    except Exception as e:
        print(f"Error leyendo {os.path.basename(file_path)}: {e}")
        return None

def determinar_si_no(texto_detalle):
    """
    Analiza el texto acumulado y determina SI o NO de manera ESTRICTA.
    Evita falsos positivos con 'NO AFILIADO EN LLAMADA'.
    """
    if pd.isna(texto_detalle) or texto_detalle == "":
        return "" 
    
    # 1. Separamos los eventos por el delimitador '||'
    # Ejemplo: "[audio1]: NO AFILIADO EN LLAMADA || [audio2]: AFILIADO EN LLAMADA"
    eventos = texto_detalle.split("||")
    
    found_affiliation = False

    for evento in eventos:
        evento = evento.strip() # Limpiamos espacios
        
        # 2. Lógica Estricta:
        # Primero verificamos si es el caso negativo explícito
        if "NO AFILIADO EN LLAMADA" in evento:
            continue # Es un NO, pasamos al siguiente evento (si existe)
            
        # Si NO es negativo, verificamos si es el positivo
        elif "AFILIADO EN LLAMADA" in evento:
            found_affiliation = True
            break # Encontramos un SI válido, dejamos de buscar
            
    if found_affiliation:
        return "SI"
    else:
        return "NO"

def main():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    transcriptions_dir = os.path.join(current_directory, 'TRANSCRIPCIONES')
    excel_file_name = 'Afiliaciones Niubiz y Vendemas_ENE-AGO 2024.xlsx'
    excel_path = os.path.join(current_directory, excel_file_name)

    if not os.path.exists(excel_path):
        print("No se encuentra el excel.")
        return

    print("Cargando Excel...")
    df = pd.read_excel(excel_path, dtype=str)
    
    # Limpieza inicial
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    df['RUC_CLEAN'] = df[COL_RUC_EXCEL].apply(clean_value)
    df['CODIGO_CLEAN'] = df[COL_CODIGO_EXCEL].apply(clean_value)

    # Inicializar columnas destino
    if COL_DETALLE not in df.columns:
        df[COL_DETALLE] = ""
    else:
        df[COL_DETALLE] = df[COL_DETALLE].astype(str).replace('nan', '')
        
    if COL_SI_NO not in df.columns:
        df[COL_SI_NO] = ""

    txt_files = glob.glob(os.path.join(transcriptions_dir, "*.txt"))
    print(f"Procesando {len(txt_files)} archivos de texto...")
    
    matches_events = 0

    # --- PASO 1: ACUMULAR DETALLES EN 'resultados_transcripciones' ---
    for txt_path in txt_files:
        data = parse_analysis_line(txt_path)
        
        if not data: continue

        veredicto = data.get('veredicto', '')
        ruc_txt = clean_value(data.get('ruc', ''))
        comercio_txt = clean_value(data.get('comercio', ''))
        nombre_archivo = os.path.basename(txt_path)

        if ruc_txt in ["", "No encontrado"] or comercio_txt in ["", "No encontrado"]:
            continue

        mask = (df['RUC_CLEAN'] == ruc_txt) & (df['CODIGO_CLEAN'] == comercio_txt)

        if mask.any():
            matches_events += 1
            indices = df[mask].index
            
            for idx in indices:
                valor_actual = str(df.at[idx, COL_DETALLE]).strip()
                nuevo_texto = f"[{nombre_archivo}]: {veredicto}"
                
                if valor_actual == "" or valor_actual.lower() == "nan":
                    df.at[idx, COL_DETALLE] = nuevo_texto
                else:
                    if nuevo_texto not in valor_actual:
                        df.at[idx, COL_DETALLE] = valor_actual + " || " + nuevo_texto
            
            print(f"[MATCH] {ruc_txt} -> {veredicto}")

    # --- PASO 2: CALCULAR SI/NO FINAL ---
    print("\nCalculando columna SI/NO con lógica estricta...")
    df[COL_SI_NO] = df[COL_DETALLE].apply(determinar_si_no)

    # Limpieza final
    df.drop(columns=['RUC_CLEAN', 'CODIGO_CLEAN'], inplace=True)
    
    output_path = os.path.join(current_directory, 'Afiliaciones_RESULTADO_FINAL.xlsx')
    df.to_excel(output_path, index=False)
    
    print("-" * 30)
    print(f"PROCESO TERMINADO.")
    print(f"Detalles actualizados: {matches_events}")
    print(f"Archivo guardado: {output_path}")

if __name__ == "__main__":
    main()