from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage
from langchain_core.runnables import RunnableLambda
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from app.llm import get_llm
from app.agent.tools import web_search, calculator

# Состояние графа — должно быть САМЫМ ПЕРВЫМ после импортов
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "add_messages"]

# Промпт для агента (ReAct-стиль)
prompt = ChatPromptTemplate.from_messages([
    ("system", """Ты полезный ассистент. Отвечай строго на русском языке.

Правила использования инструмента calculator:
- Если вопрос содержит математическое выражение — ВСЕГДА вызывай инструмент calculator ровно один раз.
- После вызова ты получишь сообщение от системы, которое начинается с "Observation:" или "Результат:" — это результат от инструмента.
- Как только ты увидишь сообщение, начинающееся с "Observation:" или "Результат:" — **немедленно** и **ТОЛЬКО** напиши строку:
Final Answer: <число>

Примеры:
Пользователь: Сколько будет 19 * 23?
Ты вызываешь инструмент → получаешь Observation: Результат: 437 → сразу пишешь Final Answer: 437

Пользователь: Сколько будет 1934 * 230?
Ты вызываешь инструмент → получаешь Observation: Результат: 444820 → сразу пишешь Final Answer: 444820

Запрещено после получения Observation:
- Писать что-то кроме Final Answer
- Повторять Observation
- Задавать вопросы
- Отказываться от ответа
- Придумывать свой результат
- Писать лишний текст"""),
    MessagesPlaceholder(variable_name="messages"),
])

llm = get_llm()
llm_with_tools = llm.bind_tools([web_search, calculator])

# Узел — вызов LLM
def call_model(state: AgentState):
    chain = prompt | llm_with_tools
    response = chain.invoke({"messages": state["messages"]})

    print("\n=== DEBUG MODEL RESPONSE ===")
    print("Content:", response.content)
    print("Tool calls:", response.tool_calls if hasattr(response, "tool_calls") else "None")
    print("===========================\n")

    return {"messages": [response]}


# Собираем граф
workflow = StateGraph(state_schema=AgentState)

# Узлы
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools=[web_search, calculator]))

# Ребра
workflow.set_entry_point("agent")
workflow.add_conditional_edges(
    "agent",
    tools_condition,
    {"tools": "tools", END: END},
)
workflow.add_edge("tools", "agent")

# Компилируем граф
graph = workflow.compile()


# Функция для запуска агента (будем использовать в API)
def run_agent(query: str, thread_id: str = "default"):
    config = {"configurable": {"thread_id": thread_id}}
    inputs = {"messages": [HumanMessage(content=query)]}

    result = graph.invoke(inputs, config=config)

    messages = result["messages"]
    if not messages:
        return "Нет ответа"

    # Ищем Final Answer в ВСЕХ сообщениях (самый надёжный способ)
    for msg in reversed(messages):
        if hasattr(msg, "content") and "Final Answer:" in msg.content:
            return msg.content.split("Final Answer:", 1)[1].strip()

    # Если нет Final Answer — возвращаем последний нормальный ответ
    last_msg = messages[-1]
    if hasattr(last_msg, "content"):
        return last_msg.content
    else:
        return str(last_msg)
