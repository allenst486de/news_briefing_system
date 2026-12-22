"""
모델 출력에 섞여 들어온 외국 문자를 잡아낸다.

대체 모델(muse-glimmer)이 한국어 문장 사이에 중국어·일본어를 섞어 쓰는 경우가 있다
(2026-09-26 발행분: '중국 지도자 접대를 앞두고对华 강경 발언을', '두 달간同居하며').
그대로 실리면 요약·카드·시사용어에 읽을 수 없는 글자가 남고, 카드 폰트에는 그 글자가 없어
빈칸이 된다. 이런 출력은 받지 않고 다시 요약하거나(기사) 버린다(용어).

한국 신문이 제목에 쓰는 한자(美·中·北·日·韓 등)는 허용한다. 그 밖의 한자는 원문에 있던
글자일 때만 허용한다 — 원문이 한자를 썼으면 요약에 옮겨 적을 수 있다.
""" 
import re

_CJK = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_KANA = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff]")
PRESS_HANJA = set("美中日北韓英佛獨露伊印與野靑靑檢軍警朝前現新舊故親反非核外總黨政法")

# 번역하다 만 영어 낱말에 한국어 어미가 붙은 것 — 대체 모델(minimax)이 쓴다
# (2026-12-06~09 발행분: 'birth했다', 'urged했다', 'struggles하며', 'artistry됐다').
# 소문자로만 된 낱말 + 하다·되다·시키다 활용만 잡는다. 'github에'·'iPhone은'처럼 조사가 붙은
# 제품명은 정상이라 두고, 원문에 있는 낱말이어도 이 꼴은 번역 실패라 막는다.
_GLUED_EN = re.compile(r"\b[a-z]{3,}(?=했|됐|하[였며고는다여지게]|한(?!테)|해|되|된|돼|시키|시켰)")

# 실제로 쓰지 않는 한글 글자 — 모델이 깨뜨린 낱말이다(2026-12월: '허깑페이스', '버핆', '국빉방문').
# KS X 1001의 2,350자에 없으면 깨진 글자로 본다. 외국 이름·외래어에 정상으로 쓰이는 글자만 뺀다
# (올해 발행분 9,712쪽에서 확인: 존 슌, 스쾃 등).
_RARE_OK = set("슌쿈뷍웟웻쾃롹녓옉펲똠쌰햏뷁")


def broken_hangul(text: str, source: str = "") -> bool:
    return any(len(c.encode("euc_kr", "ignore")) != 2 and c not in _RARE_OK and c not in (source or "")
               for c in re.findall("[가-힣]", text or ""))


def foreign_leak(text: str, source: str = "") -> bool:
    """원문(source)에 없던 중국어·일본어 글자, 번역하다 만 영어 낱말, 깨진 한글이 섞였는가"""
    if _GLUED_EN.search(text or "") or broken_hangul(text, source):
        return True
    for char in _CJK.findall(text or ""):
        if _KANA.match(char):
            if char not in (source or ""):
                return True
            continue
        if char in PRESS_HANJA or char in (source or ""):
            continue
        return True
    return False
