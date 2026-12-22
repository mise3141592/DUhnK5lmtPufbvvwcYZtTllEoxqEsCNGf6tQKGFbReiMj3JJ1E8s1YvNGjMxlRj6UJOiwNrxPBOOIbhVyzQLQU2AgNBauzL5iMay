def check(test_input: str, user_output: str) -> tuple[bool, str]:
    """
    정호중 선생님 관련 문제 스페셜 저지 함수
    
    :param test_input: 문제 데이터 (인터페이스 유지용)
    :param user_output: 사용자가 제출한 출력 문자열 (각 줄에 1번~10번 답안 입력)
    :return: (성공 여부, 채점 메시지)
    """
    # 정답 정의 (총 10문제)
    # 복수 정답이나 대소문자 구분이 필요한 항목은 세트(set)나 별도 로직으로 처리
    answers = [
        "1",                    # 객관식 1 (최적화)
        "2",                    # 객관식 2 (미분기하학)
        "3",                    # 객관식 3 (라플라스)
        "2",                    # 객관식 4 (민트초코)
        "1",                    # 객관식 5 (몬스터 망고)
        {"INTJ", "ENTJ"},       # 주관식 1 (MBTI - 둘 다 정답 인정)
        "#FFFFFF",              # 주관식 2 (최애 색)
        "3",                    # 주관식 3 (재직 기간)
        "산",                   # 밸런스 1
        "치킨"                  # 밸런스 2
    ]
    
    # 공백 정제 및 줄바꿈 분리
    if not user_output.strip():
        return False, f"형식이 올바르지 않습니다. 답안이 비어 있습니다. (총 {len(answers)}줄 제출 필요)"
        
    user_lines = [line.strip() for line in user_output.strip().split('\n')]
    
    # 줄 수 검사
    if len(user_lines) != len(answers):
        return False, f"출력 형식이 올바르지 않습니다. 총 {len(answers)}줄로 답안을 제출해야 합니다. (현재 제출: {len(user_lines)}줄)"
    
    correct_count = 0
    wrong_questions = []
    
    # 10문항 채점 시작
    for i in range(len(answers)):
        user_ans = user_lines[i]
        target_ans = answers[i]
        
        # 주관식 1번(MBTI)처럼 세트형태의 복수 정답 처리
        if isinstance(target_ans, set):
            # 대소문자 실수를 방지하기 위해 .upper() 적용
            if user_ans.upper() in target_ans:
                correct_count += 1
            else:
                wrong_questions.append(i + 1)
        # 일반 단답형 처리
        else:
            # 색상 코드나 영어의 경우를 대비해 대소문자 통일 후 비교
            if user_ans.upper() == target_ans.upper():
                correct_count += 1
            else:
                wrong_questions.append(i + 1)
                
    # 점수 계산 (10문제이므로 문제당 10점)
    score = int((correct_count / len(answers)) * 100)
    
    if correct_count == len(answers):
        return True, f"정답입니다! 만점! 당신은 편미분 방정식의 해를 구한 진정한 정호중 전문가 (점수: {score}점)"
    else:
        msg = f"틀린 문제가 있습니다. (점수: {score}점, {correct_count}/{len(answers)} 맞춤)\n"
        msg += f"틀린 문제 번호: {', '.join(map(str, wrong_questions))}"
        return False, msg