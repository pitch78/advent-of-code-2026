import re

# Pure parsing of an adventofcode.com puzzle page: no network, no file access
_ARTICLE = re.compile(r'<article class="day-desc">(.*?)</article>', re.S)
_PRE = re.compile(r'<pre><code>(.*?)</code></pre>', re.S)
_PSPLIT = re.compile(r'</?p>')  # AoC has unclosed "<p>" (2024 day 4)
_TAG = re.compile(r'<[^>]+>')
_ENT = {"&lt;": "<", "&gt;": ">", "&amp;": "&", "&quot;": '"', "&#39;": "'"}
_ENT_RE = re.compile("|".join(map(re.escape, _ENT)))

# Rules, from the most to the least specific paragraph before the <pre>
R0 = re.compile(r"^here(?:'s| is) a larger example:?$", re.I)
R1 = re.compile(r"for example:\s*$", re.I)
R2 = re.compile(r"for example\b", re.I)
R3 = re.compile(r"\bexample\b|consider the following", re.I)
TRACE = re.compile(r"^[A-Za-z][^:\n]*:\s*$")


def _text(fragment: str) -> str:
    # Tags first, then explicit entities only (AoC leaves bare '&' like "&mul[3,7]", so no html.unescape)
    return _ENT_RE.sub(lambda m: _ENT[m.group()], _TAG.sub("", fragment))


def parse_articles(page: str) -> list[list[tuple[str, str]]]:
    """[article][block] = (previous paragraph, content). Article 0 is part 1, article 1 is part 2 once unlocked."""
    out = []
    for article in _ARTICLE.findall(page):
        blocks, pos = [], 0
        for match in _PRE.finditer(article):
            pieces = [" ".join(_text(piece).split()) for piece in _PSPLIT.split(article[pos:match.start()])]
            lead = next((piece for piece in reversed(pieces) if piece), "")
            blocks.append((lead, _text(match.group(1))))
            pos = match.end()
        out.append(blocks)
    return out


def _unwrap_trace(code: str) -> str | None:
    # The input of a trace block is its first section, up to the first blank line
    section = []
    for line in code.split("\n")[1:]:
        if not line.strip():
            break
        section.append(line)
    return "\n".join(section) + "\n" if section else None


def _finish(code: str, rule: str) -> tuple[str | None, str]:
    if not code.strip():
        return None, "empty block"
    if TRACE.match(code.splitlines()[0]):
        unwrapped = _unwrap_trace(code)
        return (unwrapped, rule + "+unwrap") if unwrapped else (None, "trace")
    return code, rule


def pick_example_index(blocks: list[tuple[str, str]], prefer_larger: bool = True) -> tuple[int | None, str | None, str]:
    """(index of the selected <pre>, content, rule) or (None, None, reason)."""
    rules = ((("R0", R0),) if prefer_larger else ()) + (("R1", R1), ("R2", R2), ("R3", R3))
    for name, regex in rules:
        for index, (lead, code) in enumerate(blocks):
            if regex.search(lead):
                return (index, *_finish(code, name))
    return (0, *_finish(blocks[0][1], "R4")) if blocks else (None, None, "no <pre>")
def pick_example(blocks: list[tuple[str, str]], prefer_larger: bool = True) -> tuple[str | None, str]:
    """(content, rule) or (None, reason)."""
    _, content, rule = pick_example_index(blocks, prefer_larger)
    return content, rule
def part1_example(page: str, prefer_larger: bool = True) -> tuple[str | None, str]:
    articles = parse_articles(page)
    return pick_example(articles[0], prefer_larger) if articles else (None, "no article in page")


def part2_example(page: str, part1: str | None) -> tuple[str | None, str]:
    """Conservative: part 2 unlocked, exactly one <pre>, introduced by 'For example', different from part 1."""
    articles = parse_articles(page)
    if len(articles) < 2:
        return None, "part 2 not unlocked"
    if len(articles[1]) != 1:
        return None, f"{len(articles[1])} <pre> in part 2"
    lead, code = articles[1][0]
    if not R2.search(lead):
        return None, "no 'For example'"
    if not code.strip():
        return None, "empty block"
    if part1 is not None and code.strip() == part1.strip():
        return None, "same as part 1"
    return code, "P2"

# Expected answer of the example, from the same page
_EM = re.compile(r'<code><em>([^<]*)</em></code>')
_PARAGRAPH = re.compile(r'<p>(.*?)</p>', re.S)
_PARAM_SENTENCE = re.compile(r"\b(?:however|but|although),? (?:in|for) (?:this|the) example"
                             r"|\bin this example,? [^.]*\b(?:only|instead)\b", re.I)
_LARGER = re.compile(r'\blarger\b', re.I)
def _strip_pre(html: str) -> str:
    return _PRE.sub(" ", html)
def _without_question(html: str) -> str:
    # The last paragraph is the question ("What is ...?"): its <em> is not an answer
    paragraphs = list(_PARAGRAPH.finditer(html))
    if paragraphs and "<em>" in paragraphs[-1].group() and "?" in paragraphs[-1].group():
        return html[:paragraphs[-1].start()] + html[paragraphs[-1].end():]
    return html
def _sentences_with_answer(html: str) -> list[tuple[str, list[str]]]:
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z<])', html)
    return [(sentence, _EM.findall(sentence)) for sentence in sentences if _EM.search(sentence)]
def _plain_answer(article: str) -> str | None:
    """No <code><em>: 'So, in this example, 3 of ...'. The only number of the last sentence with 'example'."""
    paragraphs = [" ".join(_text(p).split()) for p in _PARAGRAPH.findall(_without_question(_strip_pre(article)))]
    for paragraph in reversed(paragraphs):
        for sentence in reversed(re.split(r'(?<=[.!?])\s+', paragraph)):
            if re.search(r'\bexample\b', sentence, re.I):
                numbers = re.findall(r'\d+', re.sub(r'\b(?:this|the) example\b', '', sentence, flags=re.I))
                return numbers[0] if len(numbers) == 1 else None
    return None
def parameter_warning(article: str) -> str | None:
    """Reason why the answer is probably valid only with parameters absent from the input (grid size, threshold...)."""
    paragraphs = _PARAGRAPH.findall(_strip_pre(article))
    if not paragraphs:
        return None
    texts = [" ".join(_text(p).split()) for p in paragraphs]
    numbers = lambda text: {n.replace(",", "") for n in re.findall(r'\d[\d,]*', text) if len(n.replace(",", "")) >= 2}
    unseen = numbers(texts[-1]) - numbers(" ".join(texts[:-1]))
    if unseen:
        return f"question uses {sorted(unseen)} absent from the example"
    if any(_PARAM_SENTENCE.search(text) for text in texts):
        return "example uses other parameters than the puzzle"
    return None
def _answer_after(article: str, pre_index: int) -> tuple[str | None, str]:
    pres = list(_PRE.finditer(article))
    end = pres[pre_index + 1].start() if pre_index + 1 < len(pres) else len(article)
    segment = article[pres[pre_index].end():end]
    # The question only exists at the end of the article
    near = _EM.findall(_without_question(segment) if end == len(article) else segment)
    if near:
        return near[-1], "after the <pre>"
    far = _sentences_with_answer(_without_question(_strip_pre(article[end:])))
    for sentence, answers in far:
        if _LARGER.search(sentence):
            return answers[0], "'larger' sentence"
    if far:
        return far[-1][1][-1], "end of article"
    plain = _plain_answer(article)
    return (plain, "plain text") if plain else (None, "not stated")
def part1_expected(page: str) -> tuple[str | None, str, str | None]:
    """(answer, how, parameter warning) for the example selected by part1_example()."""
    raw = _ARTICLE.findall(page)
    if not raw:
        return None, "no article in page", None
    index, example, rule = pick_example_index(parse_articles(page)[0])
    if example is None:
        return None, rule, None
    answer, how = _answer_after(raw[0], index)
    return answer, how, parameter_warning(raw[0]) if answer else None
def part2_expected(page: str, own_example: bool) -> tuple[str | None, str, str | None]:
    """own_example: part 2 has its own <pre> (input_test_2). Otherwise part 2 reuses the part 1 example."""
    raw = _ARTICLE.findall(page)
    if len(raw) < 2:
        return None, "part 2 not unlocked", None
    if own_example:
        answer, how = _answer_after(raw[1], 0)
    else:
        sentences = _sentences_with_answer(_without_question(_strip_pre(raw[1])))
        larger = [sentence for sentence in sentences if _LARGER.search(sentence[0])]
        if larger:
            answer, how = larger[0][1][0], "'larger' sentence"
        elif sentences:
            answer, how = sentences[-1][1][-1], "end of article"
        else:
            plain = _plain_answer(raw[1])
            answer, how = (plain, "plain text") if plain else (None, "not stated")
    return answer, how, parameter_warning(raw[1]) if answer else None
