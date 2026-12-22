import re,hashlib
from urllib.parse import urlparse
def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()
def valid(url):
    url = url.strip()
    # 프로토콜(http:// 또는 https://)이 없으면 임시로 https:// 추가
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
        
    try:
        result = urlparse(url)
        # 도메인에 점(.)이 포함되어 있고 올바른 도메인 패턴인지 확인
        domain_pattern = r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(result.netloc and re.match(domain_pattern, result.netloc.split(':')[0]))
    except ValueError:
        return False


def check(test_input, user_output):
 t=user_output.rstrip()
 if not valid(t):return 0,'올바른 url이 아님'
 s=sha(t)
 if s=='1e2d697ef2b27d1746149d3ff27ddbb0037159d9a035453c2979e7e0f8a6eb6a' or s=='122dd856a91ba57e1eec5f816eb9ca78bdda3bfb727f17f3a216a7e1aa3c2523':return 2550
 if s=='5135a5db0a85ce73c5462ec1a2576a5458a96afa6304053e80bf2e74077ad0c3':return 1400
 if s=='7f7ed12dfe7af503db4f7d8cfa1a264a4f9610fd6677b8ae297eb9dfafab279d':return 0,'올바른 포켓몬 짤이 아님'
 if s=='e20077ce159187ff3dc271b8b6dabbdb3cf51cd47e8b179c070834af881dc58c':return 1100,'포켓몬 형태 왜곡'
 if s=='aabb98cbf20581164abf78af38cb56f2a868cfd9332a4dca40902f3f7888b7a9':return 1600
 if s=='db5366bd2c5ee99071ed74df562ebf973bf2a7551a7b8d2cc6e041fd73708095':return 1850
 if s=='9b470cb342361e951c1bb3bbe62cd2a3a8a2e642ca9431c858622293d2d8fd16':return 2500
 if s=='56e601e06f35faf1218bb32736b8cba98abeadafd54f72a09917daa61fd79db2':return 1900
 if s=='1546aa411057f4df9ab8a795581d1bac8e446e0b3c414d5a656d6b7e73f90447':return 1650
 if s=='5cd867955dfb3fd4a489dc72c6f73fb6da8ee6f405904f6493fc0c80369dea27':return 1350,'포켓몬 형태 왜곡'
 if s=='2d5c26608130cd335c6d914d46b6da749f2d4e278cf1df1ce531d84719668a84':return 2100
 return 6.02214076e23,'채점 대기 중'
