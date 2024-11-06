import base64
from pathlib import Path
import cv2
import numpy as np
from loguru import logger


class ImageProcessing:

    #just for testing, as we won't pass the path in production version
    def process_image(self: Path) -> str:
        img = cv2.imread(str(self))
        if img is None:
            raise ValueError(f"Image not found or could not be opened: {self}")
        height, width = img.shape[:2]
        min_dimension = 300
        scale_factor = max(min_dimension / width, min_dimension / height)
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        resized_image = cv2.resize(img, (new_width, new_height))
        cv2.imwrite(f'processed_image.jpg', resized_image)
        _, buffer = cv2.imencode('.jpg', resized_image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        return img_base64

    def process_image_from_bytes(self: bytes, orientation) -> str:
        np_arr = np.frombuffer(self, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Image could not be opened from bytes.")
        height, width = img.shape[:2]
        min_dimension = 300
        scale_factor = max(min_dimension / width, min_dimension / height)
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        resized_image = cv2.resize(img, (new_width, new_height))
        if orientation == 'rotated 90° clockwise':
            logger.info("Rotating 90 degrees counterclockwise")
            transformed_image = cv2.rotate(resized_image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        elif orientation == 'rotated 90° counterclockwise':
            logger.info("Rotating 90 degrees clockwise")
            transformed_image = cv2.rotate(resized_image, cv2.ROTATE_90_CLOCKWISE)
        elif orientation == 'upside down':
            logger.info("Rotating 180 degrees")
            transformed_image = cv2.rotate(resized_image, cv2.ROTATE_180)
        else:
            transformed_image = resized_image
        _, buffer = cv2.imencode('.jpg', transformed_image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        return img_base64
