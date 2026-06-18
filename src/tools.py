from langchain.tools import tool
from src.rag import retriever
from src.web_search import perform_web_search

@tool
def search_agricultural_database(query: str) -> str:
    """Consulte esta ferramenta para obter informações dos documentos enviados pelo usuário sobre agricultura, plantio, doenças, etc. SEMPRE tente esta ferramenta antes de fazer pesquisas na internet quando a pergunta parecer estar no contexto dos documentos do usuário."""
    print(f"\n[Auditoria] TOOL CHAMADA: search_agricultural_database")
    print(f"[Auditoria] EXECUTANDO TOOL com query: {query}")
    result = retriever(query)
    if "Nenhuma informação relevante encontrada" in result:
        web_result = perform_web_search(query)
        final_result = f"A busca nos documentos locais não encontrou nada. No entanto, realizei uma busca na internet e encontrei os seguintes dados:\n\n{web_result}"
    else:
        final_result = result
        
    print(f"[Auditoria] RESULTADO TOOL (resumo): {final_result[:100]}...")
    print("[Auditoria] ENVIANDO RESULTADO AO LLM\n")
    return final_result

@tool
def search_internet(query: str) -> str:
    """Consulte esta ferramenta para pesquisar na internet sobre clima, cotações atualizadas, notícias, ou quando as informações não estiverem disponíveis no banco de dados local."""
    print(f"\n[Auditoria] TOOL CHAMADA: search_internet")
    print(f"[Auditoria] EXECUTANDO TOOL com query: {query}")
    result = perform_web_search(query)
    print(f"[Auditoria] RESULTADO TOOL (resumo): {result[:100]}...")
    print("[Auditoria] ENVIANDO RESULTADO AO LLM\n")
    return result

tools_list = [search_agricultural_database, search_internet]
