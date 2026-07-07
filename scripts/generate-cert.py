import os, ipaddress
from datetime import datetime, timedelta, timezone
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

cert_dir = r"C:\\LeangTalk\\certs"
os.makedirs(cert_dir, exist_ok=True)
key_path = os.path.join(cert_dir, "key.pem")
cert_path = os.path.join(cert_dir, "cert.pem")

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "KH"),
    x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Phnom Penh"),
    x509.NameAttribute(NameOID.LOCALITY_NAME, "Phnom Penh"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "LeangTalk"),
    x509.NameAttribute(NameOID.COMMON_NAME, "LeangTalk Local"),
])
san = x509.SubjectAlternativeName([
    x509.DNSName("localhost"),
    x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
    x509.IPAddress(ipaddress.IPv4Address("192.168.100.219")),
    x509.DNSName("192.168.100.219"),
])
now = datetime.now(timezone.utc)
cert = x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(
    key.public_key()
).serial_number(x509.random_serial_number()).not_valid_before(
    now - timedelta(days=1)
).not_valid_after(now + timedelta(days=365)).add_extension(
    san, critical=False
).add_extension(
    x509.BasicConstraints(ca=True, path_length=None), critical=True
).add_extension(
    x509.KeyUsage(
        digital_signature=True, key_encipherment=True, key_cert_sign=True,
        crl_sign=True, key_agreement=False, content_commitment=False,
        data_encipherment=False, encipher_only=False, decipher_only=False,
    ), critical=True
).sign(key, hashes.SHA256())

with open(key_path, "wb") as f:
    f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
with open(cert_path, "wb") as f:
    f.write(cert.public_bytes(serialization.Encoding.PEM))
print(f"Generated {cert_path}")
print(f"Generated {key_path}")
