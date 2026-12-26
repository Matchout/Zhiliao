"""Reproducible personal certificate v1. Sign only the APK from the build job."""
import hashlib
import os
import re
import subprocess
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec


def identity(secret):
    material = hashlib.scrypt(secret.encode(), salt=b"com.shatyuka.zhiliao/Matchout/v1",
                              n=2**17, r=8, p=1, dklen=64, maxmem=256 * 1024**2)
    curve = ec.SECP256R1()
    key = ec.derive_private_key(int.from_bytes(material, "big") % (curve.group_order - 1) + 1, curve)
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "Matchout Zhiliao")])
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(1)
            .not_valid_before(datetime(2020, 1, 1, tzinfo=timezone.utc))
            .not_valid_after(datetime(2120, 1, 1, tzinfo=timezone.utc))
            .sign(key, hashes.SHA256(), ecdsa_deterministic=True))
    return key, cert.public_bytes(ser.Encoding.DER)


def main():
    os.umask(0o077)
    secret = os.environ.pop("SIGNING_KEY", "")
    if len(secret) < 32 or not secret.isprintable() or secret.strip() != secret:
        raise SystemExit("Provide a dedicated SIGNING_KEY (32+ random characters) in Actions secrets.")
    key, cert = identity(secret)
    fingerprint = hashlib.sha256(cert).hexdigest()
    print("Certificate SHA-256:", fingerprint, flush=True)
    pin = Path("personal/certificate.sha256").read_text().strip()
    if pin == "pending":
        print("Certificate enrollment only. Pin the verified fingerprint before issuing any APK.")
        return
    if pin != fingerprint:
        raise SystemExit("Certificate not approved. Review the fingerprint before signing.")
    tools = Path(os.environ["ANDROID_HOME"]) / "build-tools/35.0.0"
    signer = tools / "apksigner"
    dest = Path("dist")
    dest.mkdir(exist_ok=True)
    apk = dest / "Zhiliao-personal.apk"
    with tempfile.TemporaryDirectory() as tmp:
        pk, der = Path(tmp) / "key.pk8", Path(tmp) / "cert.der"
        pk.write_bytes(key.private_bytes(ser.Encoding.DER, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
        der.write_bytes(cert)
        subprocess.run([signer, "sign", "--key", pk, "--cert", der,
                        "--v4-signing-enabled", "false", "--out", apk, "input/build.apk"], check=True)
    verified = subprocess.check_output([signer, "verify", "--verbose", "--print-certs", apk], text=True)
    print(verified)
    if re.findall(r"Signer #\d+ certificate SHA-256 digest: (\w+)", verified) != [pin]:
        raise SystemExit("Unexpected signer")
    package = subprocess.check_output([tools / "aapt", "dump", "badging", apk], text=True).splitlines()[0]
    if not package.startswith("package: name='com.shatyuka.zhiliao' "):
        raise SystemExit("Unexpected package")
    with zipfile.ZipFile(apk) as z:
        for item, expected in [("scope.list", "com.zhihu.android"), ("java_init.list", "com.shatyuka.zhiliao.MainHook")]:
            if z.read("META-INF/xposed/" + item).decode().strip() != expected:
                raise SystemExit("Unexpected module " + item)
    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    info = Path("input/inputs.txt").read_text() + f"{package}\ncertificate={pin}\napk={digest}\n"
    (dest / "build.txt").write_text(info)
    print(info)


if __name__ == "__main__":
    main()
