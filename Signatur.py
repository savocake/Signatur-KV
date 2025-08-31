
import json
import subprocess
import uuid
from datetime import datetime, timedelta
from pathlib import Path


def run_openssl_command(args):

    result = subprocess.run(args, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, check=True)
    output = result.stdout.strip()
    if result.stderr:
        output += "\n" + result.stderr.strip()
    return output


def generate_certificate_data(name: str, exam: str, validity_years: int = 5):

    cert_id = str(uuid.uuid4())
    issue_date = datetime.utcnow()
    expiry_date = issue_date + timedelta(days=365 * validity_years)
    cert_data = {
        "certificate_id": cert_id,
        "holder_name": name,
        "exam_name": exam,
        "issue_date": issue_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expiry_date": expiry_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return cert_data


def main():
    certificate = generate_certificate_data(
        name="Alex Gebel",
        exam="DLBISIC02-01 Kryptografische Verfahren"
    )

    base_dir = Path(__file__).resolve().parent
    cert_file = base_dir / "certificate.json"
    private_key_file = base_dir / "private_key.pem"
    public_key_file = base_dir / "public_key.pem"
    signature_file = base_dir / "certificate.sig"

    with cert_file.open("w", encoding="utf-8") as f:
        json.dump(certificate, f, indent=2)

    print(f"Certificate data written to {cert_file}")

    print("Generating RSA private key...")
    run_openssl_command([
        "openssl", "genpkey",
        "-algorithm", "RSA",
        "-out", str(private_key_file),
        "-pkeyopt", "rsa_keygen_bits:2048",
    ])
    print(f"Private key saved to {private_key_file}")

    print("Extracting public key...")
    run_openssl_command([
        "openssl", "rsa",
        "-in", str(private_key_file),
        "-pubout",
        "-out", str(public_key_file),
    ])
    print(f"Public key saved to {public_key_file}")

    print("Signing certificate with the private key...")
    run_openssl_command([
        "openssl", "dgst", "-sha256",
        "-sign", str(private_key_file),
        "-out", str(signature_file),
        str(cert_file),
    ])
    print(f"Signature saved to {signature_file}")
    print("Verifying signature...")
    verify_output = run_openssl_command([
        "openssl", "dgst", "-sha256",
        "-verify", str(public_key_file),
        "-signature", str(signature_file),
        str(cert_file),
    ])

if __name__ == "__main__":
    main()