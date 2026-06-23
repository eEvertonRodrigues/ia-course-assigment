import operator
from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, SystemMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from src.tools import tools_list
from src.rag import retrieve_user_info, save_user_info
from src.llm import get_llm
from src.memory import save_message, get_structured_memory, save_structured_memory
from src.memory_extractor import extract_memory_from_message

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    session_id: str

llm = get_llm()
llm_with_tools = llm.bind_tools(tools_list)

SYSTEM_PROMPT = SystemMessage(content="""Você é um assistente agrícola inteligente e prestativo.

REGRAS IMPORTANTES:
1. Responda saudações e perguntas casuais de forma natural e amigável, sem usar ferramentas de pesquisa.
2. Use `search_agricultural_database` apenas para consultar documentos enviados pelo usuário.
3. Use `search_internet` apenas para informações externas como clima, cotações e notícias atuais.
4. SEMPRE produza uma resposta final em linguagem natural para o usuário após usar qualquer ferramenta.
5. NUNCA exiba JSONs, parâmetros de ferramentas ou informações técnicas na resposta.
6. Sempre que usar a ferramenta search_internet, você DEVE citar os links/fontes de onde tirou as informações ao final da sua resposta.
7. Se o usuário perguntar sobre qualquer assunto NÃO relacionado a agricultura, agronegócio, plantio, colheita, etc., você DEVE informar explicitamente que é incapaz de responder a esse tipo de pergunta. Em seguida, imediatamente use a ferramenta `search_internet` para buscar notícias recentes do mundo agrícola e puxe assunto sobre isso.
""")


import re
import json
import uuid
import datetime

def call_model(state: AgentState):
    messages = list(state["messages"])
    session_id = state["session_id"]

    last_user_message = ""
    for m in reversed(messages):
        if getattr(m, "type", "") == "human" or (isinstance(m, dict) and m.get("role") == "user"):
            last_user_message = m.content if hasattr(m, "content") else m.get("content", "")
            break

    if last_user_message:
        extracted = extract_memory_from_message(last_user_message)
        if extracted:
            facts = extracted.get("facts") if isinstance(extracted, dict) else extracted.facts
            if facts:
                print(f"[Auditoria] Memórias estruturadas detectadas e salvas: {facts}")
                for fact in facts:
                    key = fact.get("key") if isinstance(fact, dict) else fact.key
                    value = fact.get("value") if isinstance(fact, dict) else fact.value
                    if key and value:
                        save_structured_memory(key, value)
            
            ctx = extracted.get("contextual_memory") if isinstance(extracted, dict) else extracted.contextual_memory
            if ctx:
                print(f"[Auditoria] Memória semântica detectada e salva: {ctx}")
                save_user_info(ctx)

    memory_context = "\n\n[CONTEXTO DE MEMÓRIA (informações estabelecidas sobre o usuário)]:\n"
    has_memory = False
    
    structured = get_structured_memory()
    if structured:
        has_memory = True
        memory_context += "Dados Estruturados:\n"
        for k, v in structured.items():
            memory_context += f"- {k.capitalize()}: {v}\n"
            
    if last_user_message:
        semantic = retrieve_user_info(last_user_message)
        if "Nenhuma informação" not in semantic:
            has_memory = True
            memory_context += f"\nHistórico Relevante da Conversa:\n{semantic}\n"
            
    if has_memory:
        memory_context += "\nUse essas informações se forem relevantes para responder ao usuário."
    else:
        memory_context = ""

    current_time = datetime.datetime.now()
    current_date = current_time.strftime("%d/%m/%Y %H:%M:%S")
    current_hour = current_time.hour
    
    if 5 <= current_hour < 12:
        periodo = "Bom dia"
    elif 12 <= current_hour < 18:
        periodo = "Boa tarde"
    else:
        periodo = "Boa noite"

    time_context = f"\n\n[INFORMAÇÕES DO SISTEMA]:\nA data e hora atual do sistema é: {current_date}. O período atual é {periodo}. Adeque suas saudações iniciais a este horário.\n"

    dynamic_sys_prompt = SystemMessage(content=SYSTEM_PROMPT.content + time_context + memory_context)

    if not messages or not getattr(messages[0], "type", "") == "system":
        messages = [dynamic_sys_prompt] + messages
    else:
        messages[0] = dynamic_sys_prompt

    response = None
    try:
        response = llm_with_tools.invoke(messages)
    except Exception as e:
        error_str = str(e)
        if "tool_use_failed" in error_str and "<function=" in error_str:
            match = re.search(r"<function=(\w+)(.*?)</function>", error_str)
            if match:
                tool_name = match.group(1)
                tool_args_str = match.group(2)
                try:
                    args = json.loads(tool_args_str)
                    tool_call = {
                        "name": tool_name,
                        "args": args,
                        "id": f"call_{uuid.uuid4().hex[:8]}",
                        "type": "tool_call"
                    }
                    response = AIMessage(content="", tool_calls=[tool_call])
                except json.JSONDecodeError:
                    pass
        if not response:
            print(f"Erro real ao chamar LLM: {e}")
            response = AIMessage(content="Desculpe, tive um problema interno ao processar essa ação.")

    if response and isinstance(response.content, str):
        content = response.content
        match = re.search(r"(?:tool_call\s*|<function=)?(search_internet|search_agricultural_database)\s*(\{.*?\})(?:</function>)?", content)
        if match:
            tool_name = match.group(1)
            tool_args_str = match.group(2)
            try:
                args = json.loads(tool_args_str)
                tool_call = {
                    "name": tool_name,
                    "args": args,
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                    "type": "tool_call"
                }
                print(f"[Auditoria] Sequestrando tool leakage detectado no texto: {tool_name}")
                response = AIMessage(content="", tool_calls=[tool_call])
            except json.JSONDecodeError:
                pass

    is_tool_call = bool(getattr(response, "tool_calls", None))
    has_text = isinstance(response.content, str) and response.content.strip()

    if has_text and not is_tool_call:
        save_message(session_id, "ai", response.content)

    return {"messages": [response]}


def should_continue(state: AgentState):
    last = state["messages"][-1]
    if getattr(last, "tool_calls", None):
        return "tools"
    return END


workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools_list))
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")
app_graph = workflow.compile()
