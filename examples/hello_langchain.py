"""A minimal Claris app backed by a LangChain Runnable.

Install with: pip install -e '.[langchain]'
Run with:     python examples/hello_langchain.py
"""
from langchain_core.runnables import RunnableLambda
import claris


def answer(inputs: dict[str, str]) -> str:
    return f"Hello from Claris. You sent: {inputs['query']}"


workflow = RunnableLambda(answer)
app = claris.serve(
    workflow,
    title="Claris Quickstart",
    description="A minimal LangChain-powered application.",
    input_key="query",
)

if __name__ == "__main__":
    app.run()
