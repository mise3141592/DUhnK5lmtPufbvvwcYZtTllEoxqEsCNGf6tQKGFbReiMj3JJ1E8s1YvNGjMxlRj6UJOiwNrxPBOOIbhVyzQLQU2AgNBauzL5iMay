from decimal import Decimal, getcontext, ROUND_FLOOR
import math

# 극한의 정밀도를 위해 계산 정밀도를 80자리로 설정
getcontext().prec = 80

def get_log10_factorial_exact(N: int) -> Decimal:
    """
    Decimal을 사용하여 N!의 log10 값을 극한의 정밀도로 계산합니다.
    Stirling 근사의 베르누이 수 항을 사용하여 오차를 10^-50 이하로 제어합니다.
    """
    dec_N = Decimal(N)
    
    # 고정밀도 상수
    PI = Decimal('3.14159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211706798214808651328230664709384460955058223172535940812848111745028410270193852110555964462294895493038196442881097566593344612847564823378678316527120190914564856692346034861045432664821339360726024914127372458700660631558817488152092096282925409171536436789259036001133053054882046652138414695194151160943305727036575959195309218611738193261179310511854807446237996274956735188575272489122793818301194912')
    LN10 = Decimal(10).ln()
    
    # Stirling 메인 항: N * ln(N) - N + 0.5 * ln(2 * pi * N)
    ln_fact = dec_N * dec_N.ln() - dec_N + Decimal('0.5') * (Decimal(2) * PI * dec_N).ln()
    
    # Stirling 보정 항 (Bernoulli numbers B_2, B_4, B_6, B_8 사용)
    term1 = Decimal(1) / (Decimal(12) * dec_N)
    term2 = Decimal(1) / (Decimal(360) * (dec_N ** 3))
    term3 = Decimal(1) / (Decimal(1260) * (dec_N ** 5))
    term4 = Decimal(1) / (Decimal(1680) * (dec_N ** 7))
    
    ln_fact += term1 - term2 + term3 - term4
    
    # ln(N!) -> log10(N!)
    log10_fact = ln_fact / LN10
    return log10_fact

def check(test_input: str, user_output: str) -> tuple[bool, str]:
    tokens = user_output.strip().split()
    
    if not tokens:
        return 0, "WA: 출력이 비어 있습니다."
    
    if len(tokens) > 1:
        return 0, f"WA: 단 하나의 정수만 출력해야 합니다. (출력된 토큰 수: {len(tokens)})"
    
    try:
        N = int(tokens[0])
    except ValueError:
        return 0, f"WA: 출력이 정수 형식이 아닙니다. ('{tokens[0]}')"
    
    MIN_N = 7
    MAX_N = 100000000000000  # 10^14
    
    if not (MIN_N <= N <= MAX_N):
        return False, f"WA: N은 {MIN_N} 이상 {MAX_N} 이하의 양의 정수여야 합니다. (입력값: {N})"
    
    # 1. log10(N!)을 80자리 정밀도로 계산
    log10_fact = get_log10_factorial_exact(N)
    
    # 2. 소수 부분(frac) 구하기: floor 적용 수정 (Decimal.quantize 또는 math.floor 사용)
    floor_log10 = Decimal(math.floor(log10_fact))
    frac_part = log10_fact - floor_log10
    
    # 3. x_N = 10^(1 + frac_part)
    x_N = Decimal(10) ** (Decimal(1) + frac_part)
    
    # 4. closest integer와의 차이 계산: |x_N - floor(x_N + 0.5)|
    nearest_int = Decimal(math.floor(x_N + Decimal('0.5')))
    diff = abs(x_N - nearest_int)
    
    # 5. 점수 S 계산
    EPSILON = Decimal('1.5e-14')
    MAX_SCORE = Decimal('998244353')
    
    if diff == Decimal(0):
        ratio = Decimal(1)
    else:
        ratio = min(Decimal(1), EPSILON / diff)
    
    S = MAX_SCORE * ratio
    
    # 점수 반환 및 만점 체크
    if ratio == Decimal(1):
        return 998244353, f"AC: 만점입니다! (Score: {MAX_SCORE})"
    else:
        return S, f"WA/Partial: 만점을 받지 못했습니다. (점수 S = {float(S):.2f} / {MAX_SCORE})"