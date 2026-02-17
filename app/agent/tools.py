from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langchain_experimental.utilities import PythonREPL

# Поиск в интернете
search = DuckDuckGoSearchRun()


@tool
def web_search(query: str) -> str:
    """Выполняет поиск в интернете через DuckDuckGo и возвращает краткий результат."""
    return search.run(query)


# Безопасный калькулятор
python_repl = PythonREPL()


@tool
def calculator(expression: str) -> str:
    """Выполняет простые математические выражения и возвращает результат."""
    try:
        result = python_repl.run(expression)
        return f"Результат: {result.strip()}"
    except Exception as e:
        return f"Ошибка вычисления: {str(e)}"
