from tp_openai import TpOpenAI

class ReferenceAnalyser:

    def __init__(self):
        self.openai_client = TpOpenAI().get_openai_client()

    def analyse(self, text):
        tp_open_ai = TpOpenAI()
        client = tp_open_ai.get_openai_client()
        response = self.openai_client.analyse_text(text)

        return response
