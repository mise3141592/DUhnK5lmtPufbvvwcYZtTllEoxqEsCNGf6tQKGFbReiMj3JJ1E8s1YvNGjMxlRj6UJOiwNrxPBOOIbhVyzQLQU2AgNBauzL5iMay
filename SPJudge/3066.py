def check(test_input: str, user_output: str) -> tuple[bool, str]:
    """
    우준선 선생님 관련 문제 스페셜 저지 함수
    
    :param test_input: 문제 데이터 (본 문제에서는 사용되지 않으나 인터페이스 유지를 위해 포함)
    :param user_output: 사용자가 제출한 출력 문자열
    :return: (성공 여부, 채점 메시지)
    """
    # 정답 리스트 (순서대로 1번 ~ 6번)
    answers = [
        "디카페인아이스아메리카노",
        "1학년부",
        "산",
        "치킨",
        "짜스",
        "두목님"
    ]
    
    # 사용자 출력을 줄바꿈 기준으로 분리하고 공백 제거
    user_lines = [line.strip() for line in user_output.strip().split('\n') if line.strip()]
    
    # 출력 줄 수가 정답 개수와 맞지 않는 경우 처리
    if len(user_lines) != len(answers):
        return False, f"출력 형식이 올바르지 않습니다. 총 {len(answers)}줄로 답안을 제출해야 합니다. (현재 제출: {len(user_lines)}줄)"
    
    correct_count = 0
    wrong_questions = []
    
    # 각 문제별 채점
    for i in range(len(answers)):
        if user_lines[i] == answers[i]:
            correct_count += 1
        else:
            wrong_questions.append(i + 1)
            
    # 점수 계산 (6문제이므로 만점은 100점, 문제당 약 16.67점 또는 개수로 표현)
    # 여기서는 직관적으로 '맞춘 개수/총 개수'와 '백분율 점수'를 같이 제공합니다.
    score = int((correct_count / len(answers)) * 100)
    
    if correct_count == len(answers):
        return True, f"정답입니다! 만점! 당신은 진정한 우준선 전문가 (점수: {score}점)"
    else:
        msg = f"틀린 문제가 있습니다. (점수: {score}점, {correct_count}/{len(answers)} 맞춤)\n"
        msg += f"틀린 문제 번호: {', '.join(map(str, wrong_questions))}"
        # 일부만 맞춘 경우에도 OJ 통과 여부(ok)는 False로 반환합니다.
        return False, msg
