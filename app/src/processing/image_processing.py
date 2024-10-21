import base64
from pathlib import Path
import cv2


class ImageProcessing:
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
        _, buffer = cv2.imencode('.jpg', resized_image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        return img_base64
