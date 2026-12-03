import datetime
import os
import sys

from prompts.environment_prompt import ENVIRONMENT_PROMPT


def api_key():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".openai_key")) as f:
        return f.read().strip()


def environment(model):
    return ENVIRONMENT_PROMPT.format(
        model=model,
        cwd=os.getcwd(),
        platform=sys.platform,
        date=datetime.date.today().strftime("%a %b %d %Y"),
    )
