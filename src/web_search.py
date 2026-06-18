from ddgs import DDGS

def perform_web_search(query: str) -> str:
    """Busca informações atualizadas na internet usando DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "Nenhum resultado encontrado para essa pesquisa."
        return "\n\n".join(
            f"**{r['title']}**\n{r['body']}\nFonte: {r['href']}" for r in results
        )
    except Exception as e:
        print(f"[Erro Web Search] {e}")
        return "Não consegui acessar a internet neste momento. Tente novamente em alguns instantes."
