"""
자주 나오는 고유명사·용어의 한국어 표기를 하나로 맞춘다.

모델마다, 같은 모델도 기사마다 표기가 달라진다(2026-12월 발행분: Anthropic → '앤스로픽'·'앤트로픽'·
'안트로픽', Hugging Face → '허깑페이스'). 두 단계로 막는다:
  1) prompt_hint — 원문에 나온 이름만 골라 프롬프트에 표준 표기를 알려 준다
  2) fix_names   — 그래도 틀리게 쓴 것 중 다른 뜻일 수 없는 표기를 고친다

이름을 추가하려면 ENTRIES에 한 줄 넣으면 된다: (원문 영어 정규식, 표준 표기, 틀린 표기 정규식).
틀린 표기는 끝소리(받침 유무)가 표준 표기와 같은 것만 넣는다 — 뒤에 붙은 조사가 어긋나지 않게.
다른 뜻으로도 쓰이거나 받침이 다르면 None으로 두고 프롬프트로만 알려 준다.
"""
import re

ENTRIES = [
    (r"Anthropic", "앤트로픽", r"앤[스쓰]로픽|안[트스쓰]로픽|앤트로핔"),
    # '허위 페이스북' 같은 말을 건드리지 않게 둘째 글자를 ㄱ·ㄲ·ㅋ + ㅣ/ㅐ 꼴 근처로 한정
    (r"Hugging ?Face", "허깅페이스", r"허(?:[기-깧끼-낗키-킿]|그깅) ?페이스(?!북)"),
    (r"OpenAI", "오픈AI", r"오픈에이아이"),
    (r"DeepMind", "딥마인드", r"딥 마인드"),
    (r"Gemini", "제미나이", None),
    (r"ChatGPT", "챗GPT", r"챗지피티"),
    (r"Palantir", "팔란티어", r"팰런티어|팔런티어|팰란티어"),
    (r"Perplexity", "퍼플렉시티", r"퍼플렉서티"),
    (r"SpaceX", "스페이스X", r"스페이스엑스"),
    (r"Megaspeed", "메가스피드", None),
    (r"Musk", "머스크", None),
    (r"Altman", "올트먼", r"(?<![가-힣])(?:알트[먼만]|올트만)"),
    (r"Amodei", "아모데이", None),
    (r"Hassabis", "허사비스", r"(?<=데미스 )하사비스"),
    (r"Jensen Huang", "젠슨 황", r"젠슨 후앙"),
    (r"Mounjaro", "마운자로", r"몬자로"),
    (r"Farage", "패라지", r"(?<![가-힣])(?:파라지|패러지)"),
    (r"Badenoch", "베이드녹", r"(?<![가-힣])[배바]데녹"),
    (r"Burnham", "버넘", r"(?<![가-힣])(?:번햄|번엄|버냄)"),
    (r"Ofcom", "오프콤", r"옴[콤컴]"),
    (r"Reform UK", "영국개혁당", None),
    # AI 기사에서 글자 그대로 옮기면 뜻이 안 통하는 말
    (r"frontier (?:AI|models?|labs?|pacing|research|compan)", "frontier는 '최첨단'(예: 최첨단 AI 모델). '최전선' 금지", None),
    (r"(?:mis)?align(?:ed|ment)", "AI의 alignment는 'AI 정렬(AI가 사람의 의도대로 움직이게 하는 것)', "
                                  "misaligned는 '사람의 의도와 어긋난'", None),
    (r"embedded (?:\w+ )?(?:researcher|engineer|reporter|journalist|in|within|at)",
     "사람이 조직에 embedded면 '파견된·상주하는'. '내장된' 금지", None),
]
_SOURCE = [(re.compile(r"\b" + en), en, ko) for en, ko, _ in ENTRIES]
_WRONG = [(re.compile(wrong), ko) for _, ko, wrong in ENTRIES if wrong]


def fix_names(text: str) -> str:
    """틀린 표기를 표준 표기로 고친다"""
    for wrong, ko in _WRONG:
        text = wrong.sub(ko, text)
    return text


def prompt_hint(source: str) -> str:
    """원문에 나온 이름의 표준 표기 안내. 해당하는 이름이 없으면 빈 문자열."""
    lines = []
    for pattern, _, ko in _SOURCE:
        found = pattern.search(source or "")
        if found:
            lines.append(f" - {ko}" if " " in ko and "'" in ko else f" - {found.group()} → {ko}")
    return "이 기사들에 나오는 이름·용어는 다음 표기를 쓰세요:\n" + "\n".join(lines) + "\n\n" if lines else ""
