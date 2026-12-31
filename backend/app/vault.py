
from sqlalchemy.orm import Session

from .database import VaultData


MAX_CIPHERTEXT_LENGTH = 10 * 1024 * 1024


def save_vault(
    db: Session,
    user_id: int,
    ciphertext_b64: str,
):
    if not ciphertext_b64:
        raise ValueError("Vault data cannot be empty")

    if len(ciphertext_b64) > MAX_CIPHERTEXT_LENGTH:
        raise ValueError("Vault data is too large")

    record = db.query(VaultData).filter(
        VaultData.user_id == user_id
    ).first()

    if record:
        record.ciphertext_b64 = ciphertext_b64
    else:
        record = VaultData(
            user_id=user_id,
            ciphertext_b64=ciphertext_b64,
        )
        db.add(record)

    db.commit()

    return record


def read_vault(
    db: Session,
    user_id: int,
):
    record = db.query(VaultData).filter(
        VaultData.user_id == user_id
    ).first()

    if record is None:
        return ""

    return record.ciphertext_b64
