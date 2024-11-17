from pathlib import Path
import base64
from PIL import Image, ImageOps
import numpy as np
from loguru import logger
import io


class ImageProcessing:
    """
    A class for processing images, including resizing and encoding them to base64.
    """

    def _resize_and_encode_image(self, img: Image.Image) -> str:
        """
        Resize the image to ensure its smallest dimension is at least 300 pixels,
        and encode it to a base64 string.

        Args:
            img (Image.Image): The image to be processed.

        Returns:
            str: The base64 encoded string of the resized image.
        """
        img = ImageOps.exif_transpose(img)  # Correct orientation using EXIF data
        resized_image = self.resize_image(img)
        buffer = io.BytesIO()
        resized_image.save(buffer, format="JPEG")
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return img_base64


    def resize_image(self, img: Image.Image) -> Image.Image:
        """
        Resize the image to ensure its smallest dimension is at least 300 pixels.
        """
        width, height = img.size
        min_dimension = 300
        scale_factor = max(min_dimension / width, min_dimension / height)
        new_size = (int(width * scale_factor), int(height * scale_factor))
        return img.resize(new_size, Image.ANTIALIAS)


    def process_image(self, path: Path) -> str:
        """
        Process an image from a file path by resizing and encoding it to base64.

        Args:
            path (Path): The file path to the image.

        Returns:
            str: The base64 encoded string of the processed image.
        """
        with Image.open(path) as img:
            return self._resize_and_encode_image(img)



    def process_image_from_bytes(self, data: bytes, orientation: str) -> str:
        """
        Process an image from byte data, apply orientation transformations if needed,
        and encode it to base64.

        Args:
            data (bytes): The byte data of the image.
            orientation (str): The orientation of the image, e.g., 'rotated 90° clockwise'.

        Returns:
            str: The base64 encoded string of the processed image.
        """
        with Image.open(io.BytesIO(data)) as img:
            img = ImageOps.exif_transpose(img)  # Correct orientation using EXIF data
        
            resized_image = self.resize_image(img)

            if orientation == 'rotated 90° clockwise':
                logger.info("Rotating 90 degrees counterclockwise")
                transformed_image = resized_image.rotate(-90, expand=True)
            elif orientation == 'rotated 90° counterclockwise':
                logger.info("Rotating 90 degrees clockwise")
                transformed_image = resized_image.rotate(90, expand=True)
            elif orientation == 'upside down':
                logger.info("Rotating 180 degrees")
                transformed_image = resized_image.rotate(180, expand=True)
            else:
                transformed_image = resized_image

            buffer = io.BytesIO()
            transformed_image.save(buffer, format="JPEG")
            img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return img_base64
