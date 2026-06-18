from pydantic import BaseModel, Field
from typing import List, Optional
from langchain_core.prompts import ChatPromptTemplate

class UserFact(BaseModel):
    category: str = Field(description="A categoria do fato: 'pessoal', 'localizacao', 'preferencias', 'profissional', 'objetivos'")
    key: str = Field(description="A chave ou nome do dado extraído em letras minúsculas (ex: 'nome', 'idade', 'cidade', 'curso', 'profissao')")
    value: str = Field(description="O valor da informação extraída exatamente como dita (ex: 'Everton', '22', 'Crateús')")
    is_update: bool = Field(description="Verdadeiro se o usuário está corrigindo, alterando ou atualizando uma informação (ex: 'na verdade eu tenho 23', 'agora moro em SP')")

class ExtractedMemory(BaseModel):
    facts: List[UserFact] = Field(description="Fatos diretos e estruturados encontrados na mensagem")
    contextual_memory: Optional[str] = Field(description="Informações longas, contexto amplo, interesses abstratos ou histórias que não cabem em chave-valor simples")

import os
from langchain_groq import ChatGroq

# Modelo leve dedicado para extração de memória (preserva cota do modelo principal)
_extractor_llm = ChatGroq(
    model_name=os.getenv("EXTRACTOR_MODEL", "llama-3.1-8b-instant"),
    temperature=0
)
structured_llm = _extractor_llm.with_structured_output(ExtractedMemory)

prompt = ChatPromptTemplate.from_messages([
    ("system", """Você é um especialista em extração de memória. 
Sua tarefa é analisar a mensagem do usuário e extrair todas as informações pessoais, fatos concretos e contextos.
Se a mensagem não contiver informações sobre o usuário, retorne listas vazias.
Se o usuário corrigir algo, marque is_update como True."""),
    ("human", "{user_message}")
])

extractor_chain = prompt | structured_llm

def extract_memory_from_message(user_message: str) -> Optional[ExtractedMemory]:
    try:
        return extractor_chain.invoke({"user_message": user_message})
    except Exception as e:
        print(f"[Auditoria] Erro ao extrair memória: {e}")
        return None
