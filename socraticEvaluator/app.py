from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
import json
import os

app = Flask(__name__)

def cargar_reglas_pedagogicas():
    ruta_json = 'gemini-code-1791594170122.json'
    if os.path.exists(ruta_json):
        with open(ruta_json, 'r', encoding='utf-8') as archivo:
            return archivo.read()
    return "{}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/evaluar', methods=['POST'])
def evaluar_texto():
    # Obtiene la API Key configurada en las Variables de Entorno de Railway
    api_key = os.environ.get("GEMINI_API_KEY", "")
    
    if not api_key:
        return jsonify({'error': 'Error de configuración: Falta la variable GEMINI_API_KEY en Railway.'}), 500

    client = genai.Client(api_key=api_key)
    datos = request.get_json()
    texto_usuario = datos.get('texto', '')
    
    if not texto_usuario.strip():
        return jsonify({'error': 'El texto está vacío.'})

    reglas_json = cargar_reglas_pedagogicas()

    prompt_sistema = f"""
    Eres un Evaluador Pedagógico de Escritura Académica.
    Basarás tu evaluación ESTRICTAMENTE en este JSON: {reglas_json}

    Evalúa el texto: "{texto_usuario}"

    Estructura OBLIGATORIA:
    {{
        "precision_porcentaje": 85, 
        "diagnostico_general": "Diagnóstico del tipo de texto y fuentes usadas",
        "errores_detectados": [
            {{
                "capa": "Ortografía / Estilo / Citación",
                "fragmento_original": "Frase exacta con error",
                "correccion_sugerida": "Corrección",
                "explicacion": "Justificación breve"
            }}
        ],
        "analisis_repeticiones": [
            {{
                "palabra": "palabra",
                "cantidad": 3,
                "sugerencias": "sinónimo1, sinónimo2"
            }}
        ],
        "quiz": [
            {{
                "pregunta": "Pregunta",
                "fragmento_error": "Error exacto",
                "opciones": ["A", "B", "C"],
                "indice_correcto": 0,
                "explicacion": "Justificación"
            }}
        ]
    }}
    
    REGLAS ESTRICTAS DE VELOCIDAD:
    1. 'errores_detectados': MÁXIMO 4 errores.
    2. 'analisis_repeticiones': MÁXIMO 3 palabras repetidas.
    3. 'quiz': EXACTAMENTE 2 preguntas.
    """

    try:
        response = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=prompt_sistema,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            )
        )
        
        datos_respuesta = json.loads(response.text)
        return jsonify(datos_respuesta)
        
    except json.JSONDecodeError:
        return jsonify({'error': 'La IA generó un formato corrupto. Por favor, intenta de nuevo.'})
    except Exception as e:
        return jsonify({'error': f"Error interno: {str(e)}"})

if __name__ == '__main__':
    # Configuración de puerto dinámico para compatibilidad local y nube
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)