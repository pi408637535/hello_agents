from typing import Optional, Iterator

from ..core.agent import Agent
from ..core.llm import HelloAgentsLLM
from ..core.config import Config
from ..core.message import Message


class MySimpleAgent(Agent):
    """简单的对话Agent"""

    def __init__(
            self,
            name: str,
            llm: HelloAgentsLLM,
            system_prompt: Optional[str] = None,
            config: Optional[Config] = None
    ):
        super().__init__(name, llm, system_prompt, config)

    # old版本采用chat方式
    def run(self, input_text: str, **kwargs) -> str:
        """运行Agent"""
        messages = []
        for his in self._history:
            messages.append({'role':his.role, 'content':his.content})

        messages.append({'role':'user', 'content':input_text})

        response = self.llm.invoke(
            messages, **kwargs
        )
        self._history.append(Message(response, "system"))
        return response
