from loguru import logger
from fastapi import APIRouter, Depends, HTTPException
from llm.create_issue_processor import CreateIssueProcessor
from model.address_request import AddressRequest
from model.address_response import AddressResponse
from model.address import Address
from model.issue_dates import IssueDates
from model.issue_descrition_request import IssueDescriptionRequest
from model.issue_descrition_response import IssueDescriptionResponse
from model.response_models import IssueCategoryResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

router = APIRouter(prefix="/api/v1/create_issue")
create_issue_processor = CreateIssueProcessor()
security = HTTPBearer()


@router.post("/issue_category", tags=["create_issue"], response_model=IssueCategoryResponse)
async def get_issue_category(description: IssueDescriptionRequest):
    """
    Retrieve the category of the issue reported by the user.

    Returns:
        IssueCategoryResponse: A JSON object containing the issue category.
    """
    logger.info(description)
    try:
        category = create_issue_processor.request_issue_category(description.issue_description)
        return category
    except Exception as e:
        logger.error(f"Error getting issue category: {e}")
        raise HTTPException(status_code=500, detail="Error processing issue category")


@router.get("/address", tags=["create_issue"], response_model=AddressResponse)
async def get_address(address_request: AddressRequest, credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Retrieve the address of the property from the user.

    Returns:
        AddressResponse: A JSON object containing the address.
    """
    try:
        address = create_issue_processor.request_address(address_request.address)
        return {"address": address}
    except Exception as e:
        logger.error(f"Error getting address: {e}")
        raise HTTPException(status_code=500, detail="Error processing address")


@router.get("/issue_description", tags=["create_issue"], response_model=IssueDescriptionResponse)
async def get_issue_description(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Retrieve the description of the issue reported by the user.

    Returns:
        IssueDescriptionResponse: A JSON object containing the issue description.
    """
    try:
        description = create_issue_processor.request_issue_description()
        return {"issue_description": description}
    except Exception as e:
        logger.error(f"Error getting issue description: {e}")
        raise HTTPException(status_code=500, detail="Error processing issue description")

@router.get("/issue_dates", tags=["create_issue"], response_model=IssueDates)
async def get_issue_dates(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Retrieve the dates related to the issue reported by the user.

    Returns:
        IssueDatesResponse: A JSON object containing the issue dates.
    """
    try:
        issue_dates = create_issue_processor.request_issue_dates()
        return {"issue_dates": issue_dates}
    except Exception as e:
        logger.error(f"Error getting issue dates: {e}")
        raise HTTPException(status_code=500, detail="Error processing issue dates")


@router.get("/validate_address/{threadId}", tags=["create_issue"], response_model=AddressResponse)
async def validate_address(address: Address, threadId: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Validate and format the address provided by the user.

    Returns:
        AddressResponse: A JSON object containing the validated and formatted address.
    """
    try:

        validated_address: AddressResponse = create_issue_processor.request_address_validator(address.address, threadId, entityId=str(0))
        return validated_address
    except Exception as e:
        logger.error(f"Error validating address: {e}")
        raise HTTPException(status_code=500, detail="Error validating address")
