import re


def extract_steps(text: str) -> list[str]:
    steps = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^\d+\.", line):
            steps.append(line)
    return steps
