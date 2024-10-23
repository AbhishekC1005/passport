import time
from loguru import logger
from llm.image_description_processor import ImageDescriptionProcessor
from llm.passport_processor import PassportProcessor
from llm.sentiment_processor import SentimentProcessor
from model.sentiment_extract import SentimentExtract


def test_passport_processor():
    logger.info("Test something")
    passport_processor = PassportProcessor()

    start_time = time.time()
    response = passport_processor.passport_processing("test_passport.jpeg")
    logger.info(response)
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")

    assert True

def test_image_description_processor():
    logger.info("Test something")
    image_description_processor = ImageDescriptionProcessor()

    start_time = time.time()
    response = image_description_processor.image_processing("image.png")
    logger.info(response)
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")

    assert True

def test_sentiment():
    logger.info("Test sentiment")
    sentiment_processor = SentimentProcessor()

    start_time = time.time()
    result: SentimentExtract = sentiment_processor.sentiment_processing("I am happy")
    end_time = time.time()

    elapsed_time = (end_time - start_time)
    logger.info(f"Elapsed time: {elapsed_time:.2f} s")
    logger.info(result)