from main import get_certs_from_s3_bucket

def test_download_certs():
    # Call the function
    cert_path, key_path = get_certs_from_s3_bucket()


