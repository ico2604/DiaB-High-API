import bcrypt


# 회원가입 할 때, 비밀번호 해시를 생성
def hash_password(plain_password: str):
    password_hash_bytes: bytes = bcrypt.hashpw(
        plain_password.encode(),
        bcrypt.gensalt(),
    )
    return password_hash_bytes.decode()


# 로그인 할 때, 비밀번호를 검증
def verify_password(plain_password: str, hash_password: str):
    try:
        return bcrypt.checkpw(plain_password.encode(), hash_password.encode())
    except Exception:
        return False
