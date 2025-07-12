import pathlib
import os
import uvicorn
import boto3
from loguru import logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from config import tp_config, cert_path, key_path
from routers import sentiment_router, passport_router, health_router, favicon_router, docs_router, create_issue_router, \
    image_fault_router, summary_and_message_router, gas_certificate_router, suggestions_router, \
    electric_certificate_router, chatbot_router, inventory_router, describe_image_router
from middleware.jwt_middleware import JWTMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

security_scheme = {
    "BearerAuth": {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
}

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Tenancy Passport API",
        version="0.0.1",
        summary="Tenancy Passport API, empowering efficiency",
        description="Tenancy Passport API.",
        routes=app.routes,
    )
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }

    # Add JWT Bearer Auth to OpenAPI schema
    openapi_schema["components"]["securitySchemes"] = security_scheme

    # Apply the security scheme globally
    openapi_schema["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

tags_metadata = [
    {
        "name": "passport",
        "description": "Operations related to passport processing. Requires authentication.",
    },
    {
        "name": "sentiment",
        "description": "Operations related to sentiment analysis. Requires authentication.",
    },
    {
        "name": "health",
        "description": "Health Checking Endpoint. Does not require authentication.",
    },
    {
        "name": "create_issue",
        "description": "Create an issue. Requires authentication.",
    }

]

app = FastAPI(title="Tenancy Passport AI", favicon="/favicon.ico",  docs_url="/docs", redoc_url="/redoc", openapi_tags=tags_metadata)

app.openapi = custom_openapi

app.add_middleware(JWTMiddleware)

app.include_router(health_router.router)
app.include_router(create_issue_router.router)
app.include_router(passport_router.router)
app.include_router(sentiment_router.router)
app.include_router(image_fault_router.router)
app.include_router(favicon_router.router)
app.include_router(summary_and_message_router.router)
app.include_router(gas_certificate_router.router)
app.include_router(suggestions_router.router)
app.include_router(electric_certificate_router.router)
app.include_router(chatbot_router.router)
app.include_router(docs_router.router)
app.include_router(inventory_router.router)
app.include_router(describe_image_router.router)


instrumentator = Instrumentator(
    excluded_handlers=["/metrics", "/health"],
)

# Add Prometheus middleware
instrumentator.instrument(app).expose(app)
# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins= tp_config["CORS"]["ORIGINS"], 
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_certs_from_s3_bucket():
    s3 = boto3.client('s3')
    bucket_name = tp_config["AWS"]["S3_BUCKET_NAME"]

    # Download Certificate
    s3_object_key = 'certs/cert.pem'
    local_path = pathlib.Path(__file__).parent.parent.parent  / 'certs/'

    # Ensure the directory exists
    local_path.mkdir(parents=True, exist_ok=True)

    local_cert_path = local_path / 'cert.pem'
    response_cert = s3.download_file(bucket_name, s3_object_key, local_cert_path)

    logger.info(f'Cert Download: {response_cert}')

    logger.info(f"Downloaded certificate to {local_cert_path}")

    # Download Private Key
    s3_object_key = 'certs/privkey.pem'
    local_key_path = local_path / 'privkey.pem'
    response_key = s3.download_file(bucket_name, s3_object_key, local_key_path)

    logger.info(f'Priv Key Download: {response_key}')

    return cert_path, key_path


def get_secrets_for_python_ai():
    # Set the current directory
    local_path_to_app = pathlib.Path(__file__).parent.parent

    # Define the output file
    output_file = local_path_to_app / 'src/config/vaulted.toml'

    logger.info(f"Getting Secrets for Python AI: ({output_file})")

    # Ensure the parent directories exist
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Ensure the file exists and clear it
    with open(output_file, 'w') as f:
        pass

    # Get the list of parameter names that start with "tp-"
    ssm_client = boto3.client('ssm', region_name='eu-west-2')
    response = ssm_client.describe_parameters(
        ParameterFilters=[{'Key': 'Name', 'Option': 'BeginsWith', 'Values': ['tp-']}]
    )
    parameter_names = [param['Name'] for param in response['Parameters']]

    # Loop through each parameter name
    with open(output_file, 'a') as f:
        for param_name in parameter_names:
            # Get the parameter value, decrypting it
            param_value = ssm_client.get_parameter(
                Name=param_name, WithDecryption=True
            )['Parameter']['Value']

            if param_name == "tp-sm-ps-gcp-service-account-key":
                escaped_value = param_value.encode('unicode_escape').decode()
                f.write(f"TP-SM-PS-GCP-SERVICE-ACCOUNT-KEY = '''{escaped_value}'''\n")
            else:
                # Append the parameter in the format key = "value" to the output file
                f.write(f"{param_name.upper()} = \"{param_value}\"\n")

    print(f"Parameters have been saved to {output_file}")

if __name__ == '__main__':
    get_secrets_for_python_ai()
    get_certs_from_s3_bucket()

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        ssl_keyfile=str(key_path),
        ssl_certfile=str(cert_path)
    )
