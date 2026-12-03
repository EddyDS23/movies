import jwt

def createToken(data: dict) -> str:
    token : str = jwt.encode(payload=data,key='waxhoTux',algorithm='HS256')
    return token


def validateToken(token:dict) -> dict:
    data : dict = jwt.decode(token, key='waxhoTux',algorithms='HS256')
    return data