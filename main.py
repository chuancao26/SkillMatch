from fastapi import FastAPI, UploadFile, File, Form, HTTPException
import json

from schemas import UserProfile
from utils import parse_pdf

# from core.ai_matcher import matcher # Descomentar cuando tengas el matcher

app = FastAPI(title="SkillMatch MVP Backend")

@app.get("/")
async def root():
    return {"Hello": "World"}


@app.post("/api/process-profile")
async def process_profile(
        cv_file: UploadFile = File(...),
        profile_data: str = Form(...)  # <--- CAMBIO: Recibimos string puro (str), no Json[...]
):
    # 1. Limpieza y validación manual (Más robusto para MVPs)
    try:
        # Imprimimos lo que llega para ver si hay basura
        print(f"DEBUG RAW JSON: {profile_data!r}")

        profile_dict = json.loads(profile_data)
        user_profile = UserProfile(**profile_dict)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"El JSON tiene errores de formato: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Error validando datos: {str(e)}")


    # 1. Procesar el PDF
    print(f"--> Recibiendo archivo: {cv_file.filename}")
    file_content = await cv_file.read()
    cv_text = parse_pdf(file_content)

    if not cv_text:
        raise HTTPException(status_code=400, detail="El PDF no contiene texto legible")

    profile_text = user_profile.get_enriched_text()

    # 3. CREAR EL SUPERPERFIL (Fusión)
    # Este es el texto final que irá a los Embeddings
    super_profile_text = (
        f"--- CONTENIDO DEL CV ---\n"
        f"{cv_text}\n"
        f"------------------------\n"
        f"{profile_text}"
    )

    # =================================================================
    # ZONA DE DEBUGGING (Esto saldrá en tu terminal donde corre uvicorn)
    # =================================================================
    print("\n" + "=" * 50)
    print("DEBUG: TEXTO ENVIADO AL CORE DE IA")
    print("=" * 50)
    print(super_profile_text)
    print("=" * 50 + "\n")
    # =================================================================

    # 4. LLAMAR AL CORE (Ejemplo)
    # matches = matcher.find_matches(super_profile_text)

    return {
        "status": "success",
        "message": "Perfil procesado correctamente",
        "debug_info": {
            "pdf_length": len(cv_text),
            "profile_context_length": len(profile_text),
            "total_tokens_approx": len(super_profile_text) / 4
        },
        # "matches": matches  <-- Aquí irían tus resultados
    }