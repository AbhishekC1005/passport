import time
from loguru import logger
from llm.tp_openai import TpOpenAI

def test_something():
    logger.info("Test something")
    tp_openai = TpOpenAI()

    start_time = time.time()
    tp_openai.passport_processing("test_passport.jpeg")
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")

    assert True