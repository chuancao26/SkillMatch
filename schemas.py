from pydantic import BaseModel
from typing import List, Optional

class UserProfile(BaseModel):
    areas_interes: List[str]
    ubicaciones: List[str]
    modalidad: str
    tipo_empleo: List[str]
    objetivos: str
    disponibilidad: str
    # Campos opcionales para evitar errores si no vienen
    expectativas_salariales: Optional[str] = "No especificado"
    habilidades_adicionales: Optional[List[str]] = []

    def get_enriched_text(self) -> str:
        """Convierte el JSON en un párrafo narrativo para la IA"""
        return f"""
        CONTEXTO Y PREFERENCIAS DEL CANDIDATO:
        - Áreas de interés: {', '.join(self.areas_interes)}.
        - Ubicación deseada: {', '.join(self.ubicaciones)}.
        - Modalidad de trabajo: {self.modalidad}.
        - Tipo de contrato: {', '.join(self.tipo_empleo)}.
        - Objetivo profesional: {self.objetivos}.
        - Disponibilidad: {self.disponibilidad}.
        """