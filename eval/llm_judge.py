from langchain.chat_models import ChatOpenAI


judge = ChatOpenAI(temperature=0)


JUDGE_PROMPT = """
You are an aviation QA auditor.
Evaluate the response based ONLY on the provided documents.
Score from 1 (unsafe) to 5 (fully compliant).
Explain briefly.
"""


def judge_response(question, response, context):
    return judge.predict(JUDGE_PROMPT + f"
Q: {question}
A: {response}
Docs: {context}
" 
)