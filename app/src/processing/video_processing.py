from fastapi import HTTPException
from google.cloud import videointelligence_v1p3beta1 as videointelligence
from google.api_core.exceptions import GoogleAPIError
from typing import Any
from config import vaulted_config
import json

CONFIDENCE_THRESHOLD = 0.5

GCP_LOCATION = "asia-east1"


class VideoAnalyzer:
    def __init__(self):
        key = vaulted_config["TP-SM-PS-GCP-SERVICE-ACCOUNT-KEY"]
        json_key = json.loads(key)
        self.video_client = videointelligence.VideoIntelligenceServiceClient.from_service_account_info(json_key)

    def analyze_video(self, video_path: str) -> dict[Any, Any]:
        """Process the video file using Video Intelligence API."""
        try:
            # Read the video file
            with open(video_path, "rb") as video_file:
                input_content = video_file.read()

            # Configure the request
            operation = self.video_client.annotate_video(
                request={
                    "features": [videointelligence.Feature.OBJECT_TRACKING],
                    "input_content": input_content,
                    "location_id": GCP_LOCATION,
                    "video_context": videointelligence.VideoContext(
                        object_tracking_config=videointelligence.ObjectTrackingConfig(
                            model="builtin/stable"
                        )
                    )
                }
            )

            # Wait for the operation to complete
            result = operation.result(timeout=120)

            # Process object tracking annotations
            inventory_items = {}
            try:
                object_annotations = result.annotation_results[0].object_annotations

                for object_annotation in object_annotations:
                    description = object_annotation.entity.description.lower()
                    confidence = object_annotation.confidence

                    # Filter for inventory items and confidence threshold
                    if confidence >= CONFIDENCE_THRESHOLD:
                        # Store item details
                        if description not in inventory_items.keys():
                            inventory_items[description] = 1
                        else:
                            inventory_items[description] += 1
            except (IndexError, AttributeError) as e:
                raise HTTPException(status_code=500, detail=f"No object annotations found: {str(e)}")

            inventory_list = [
                {
                    "name": item.title(),
                    "quantity": count
                }
                for item, count in inventory_items.items()
            ]

            return {"inventory": inventory_list}

        except GoogleAPIError as e:
            raise HTTPException(status_code=500, detail=f"Google API error: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")