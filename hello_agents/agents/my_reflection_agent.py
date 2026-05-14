from typing import Optional, Iterator

from exchange_calendars.exchange_calendar_xtai import bridge_fri

from ..core.agent import Agent
from ..core.llm import HelloAgentsLLM
from ..core.config import Config
from ..core.message import Message



class MyReflectionAgent(Agent):
    """简单的对话Agent"""

    def __init__(
            self,
            name: str,
            llm: HelloAgentsLLM,
            max_iterations = 3,
            system_prompt: Optional[str] = None,
            config: Optional[Config] = None
    ):
        super().__init__(name, llm, system_prompt, config)
        self.max_iterations = max_iterations

    # old版本采用chat方式
    def run(self, input_text: str, **kwargs) -> str:
        """运行Agent"""

        #simple_agent
        simple_messages = []
        simple_messages.append({'role': 'assistant', 'content': 'Python Code Expert'})
        simple_messages.append({'role': 'user', 'user': input_text})
        simple_response = self.llm.invoke(
            simple_messages, **kwargs
        )

        is_passing, feedback,


        #execute code
        #...
        #code、execute、input_text --agent--> reflection
        # reflection + code --agent-->
        for i in range(self.max_iterations):
            reflection = gen.self_reflection(
                cur_func_impl, cur_feedback, model)
            reflections += [reflection]

            cur_func_impl = gen.func_impl(
                func_sig=item["prompt"],
                model=model,
                strategy="reflexion",
                prev_func_impl=cur_func_impl,
                feedback=cur_feedback,
                self_reflection=reflection,
            )

            is_passing, cur_feedback, _ = exe.execute(
                cur_func_impl, tests_i)
            test_feedback.append(cur_feedback)

            if is_passing:
                break




        messages = []
        for his in self._history:
            messages.append({'role':his.role, 'content':his.content})

        messages.append({'role':'user', 'content':input_text})

        response = self.llm.invoke(
            messages, **kwargs
        )
        self._history.append(Message(response, "system"))
        return response
