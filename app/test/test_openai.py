import time
from loguru import logger
from llm.tp_openai import TpOpenAI


def test_something():
    logger.info("Test something")
    tp_openai = TpOpenAI()

    start_time = time.time()
    result = tp_openai.passport_processing("test_passport.jpeg")
    logger.info(result)
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")

    assert True


def test_sentiment():
    logger.info("Testing sentiment")
    tp_openai = TpOpenAI()
    start_time = time.time()
    result = tp_openai.sentiment_processing(
        "The tenant upstairs constantly causes disturbances, making the building a stressful place to live")
    logger.info(result)
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")

    assert True


if __name__ == '__main__':
    test_something()
