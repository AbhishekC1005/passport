# Tenancy Passport AI Layer

This repository contains the AI layer for Tenancy Passport. It provides capabilities for processing passport images and classifying sentiment from text inputs.

## EXTREME CAUTION

<span style="color:red">**Do not commit credentials into the GitHub repository.** Ensure that all sensitive information such as API keys and passwords are stored securely and are not included in the codebase.</span>

## API Documentation

- **Swagger Endpoint**: Accessible at [`/docs`](https://ai.tenancypassport.com/docs)
- **Redoc API**: Accessible at [`/redoc`](https://ai.tenancypassport.com/redoc)

## Supported Capabilities

### A) Passport Processing

This feature allows for the processing of passport images. It can handle file uploads in various formats such as PDF, PNG, and JPEG.

### B) Sentiment Classification

This feature classifies the sentiment of text inputs, providing insights into the emotional tone of the text.

## Getting Started

### Prerequisites

- Python 3.11+
- pip

### Installation

1. Clone the repository:
    ```sh
    git clone https://github.com/yourusername/tenancy-passport-ai-layer.git
    cd tenancy-passport-ai-layer
    ```

2. Install the required dependencies:
    ```sh
   cd app
    pip install -r requirements.txt
    ```

### Running the Application

To start the application, run the following command:
```sh
cd src
python main.py
```
This will start the FastAPI application, and you can access the API documentation at the endpoints mentioned above.

## Testing

Unit tests are located in the `tests` folder. We use the `pytest` framework for testing. To add new unit tests, create test files in the `tests` folder and follow the naming convention `test_*.py`.

To run the tests, use the following command:
```sh
pytest
```

## API Structure

We structure our API endpoints and group them into router files located in the `routers/` folder. Each router file corresponds to a specific feature or functionality of the application. For example:

- `passport_router.py` handles endpoints related to passport processing.
- `sentiment_router.py` handles endpoints related to sentiment classification.

Each router is defined using FastAPI's `APIRouter` and is prefixed with a versioned path (e.g., `/api/v1/passport`).

This structure helps in organizing the codebase and makes it easier to manage different API endpoints.


## Prometheus Metrics

This application is instrumented with Prometheus, a powerful monitoring and alerting toolkit. Prometheus metrics are exposed at the `/metrics` endpoint, providing valuable insights into the application's performance, behavior, and health.

This feature significantly enhances the observability of our application, enabling more effective monitoring, troubleshooting, and optimization.

## Contributing
