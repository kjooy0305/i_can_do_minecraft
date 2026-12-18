"""lessons/*.md -> docs/*.html (정적 사이트). 실행: python3 tools/build.py"""
import html, re, pathlib
from markdown_it import MarkdownIt

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "lessons", ROOT / "docs"
SECTIONS = [
    ("A", "기초: 명령어와 좌표"),
    ("B", "명령 블록과 점수판"),
    ("C", "데이터·저장소·매크로"),
    ("D", "데이터팩 심화와 리소스팩"),
    ("E", "개체·디스플레이·보스"),
    ("F", "최종: 고퀄 맵 만들기"),
]
CSS = """
:root{--bg:#fbfaf7;--fg:#1f2328;--mute:#667;--line:#e3e0d8;--acc:#2f7d32;--code:#f1efe8;--card:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#15181c;--fg:#e4e6ea;--mute:#9aa3ad;--line:#2c3138;--acc:#7bc67e;--code:#20252b;--card:#1b1f24}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 system-ui,-apple-system,"Noto Sans KR","Malgun Gothic",sans-serif;-webkit-text-size-adjust:100%}
main{max-width:860px;margin:0 auto;padding:20px 18px 80px}
a{color:var(--acc)}
h1{font-size:1.6rem;line-height:1.35;margin:.6em 0}
h2{font-size:1.3rem;margin-top:2em;padding-top:.6em;border-top:1px solid var(--line)}
h3{font-size:1.1rem;margin-top:1.6em}
code{background:var(--code);padding:.1em .35em;border-radius:4px;font:0.9em/1.5 ui-monospace,"D2Coding",Consolas,monospace;word-break:break-all}
pre{background:var(--code);padding:12px 14px;border-radius:8px;overflow-x:auto;border:1px solid var(--line)}
pre code{background:none;padding:0;word-break:normal;white-space:pre}
table{border-collapse:collapse;display:block;overflow-x:auto;max-width:100%}
th,td{border:1px solid var(--line);padding:6px 10px;vertical-align:top}
th{background:var(--code)}
blockquote{margin:1em 0;padding:.2em 1em;border-left:4px solid var(--acc);background:var(--card)}
nav.top,nav.bottom{display:flex;justify-content:space-between;gap:10px;font-size:.92rem;margin:10px 0}
nav.bottom{margin-top:48px;padding-top:16px;border-top:1px solid var(--line)}
nav a{text-decoration:none}
.sec{margin:28px 0 8px;font-size:1.15rem}
ul.toc{list-style:none;padding:0;margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px}
ul.toc li{border-top:1px solid var(--line)}
ul.toc li:first-child{border-top:0}
ul.toc a{display:flex;gap:12px;padding:11px 14px;text-decoration:none;color:var(--fg)}
ul.toc a:hover{background:var(--code)}
ul.toc b{color:var(--acc);min-width:2.6em}
.tag{font-size:.75rem;color:var(--mute);border:1px solid var(--line);border-radius:10px;padding:0 7px;margin-left:auto;white-space:nowrap;align-self:center}
.note{color:var(--mute);font-size:.92rem}
"""

def page(title, body, depth_prefix=""):
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head>
<body><main>{body}</main></body></html>
"""

def key(p):
    m = re.match(r"([A-F])(\d+)", p.stem)
    return (m.group(1), int(m.group(2)))

def main():
    OUT.mkdir(exist_ok=True)
    files = sorted(SRC.glob("*.md"), key=key)
    info = []
    for p in files:
        text = p.read_text(encoding="utf-8")
        first = text.splitlines()[0].lstrip("# ").strip()
        title = first[len(p.stem):].strip() if first.startswith(p.stem) else first
        supp = bool(re.search(r"^- 구간:.*보충", text, re.M))
        info.append((p, text, title, supp))
    for i, (p, text, title, supp) in enumerate(info):
        body = MarkdownIt("commonmark").enable("table").render(text)
        prev = f'<a href="{info[i-1][0].stem}.html">← {info[i-1][0].stem}</a>' if i else "<span></span>"
        nxt = f'<a href="{info[i+1][0].stem}.html">{info[i+1][0].stem} →</a>' if i + 1 < len(info) else "<span></span>"
        nav = f'{prev}<a href="index.html">목차</a>{nxt}'
        (OUT / f"{p.stem}.html").write_text(
            page(f"{p.stem} {title}", f'<nav class="top">{nav}</nav>{body}<nav class="bottom">{nav}</nav>'),
            encoding="utf-8")
    parts = ["<h1>마인크래프트 명령어 수업</h1>",
             '<p>명령어 한 줄에서 시작해 데이터팩·리소스팩으로 고퀄 맵을 만들기까지, 57회 수업입니다. '
             '마인크래프트 자바 에디션 <b>26.4</b> 기준이며, 교재 맵의 코드는 원본 버전(26.1~26.3 등)을 밝히고 버전별 차이를 메모로 달았습니다.</p>',
             '<p class="note">주의: 이 수업은 게임에서 직접 실행해 검증하지 못했습니다(글·위키·맵 파일 대조로만 검사). '
             '본문에 "미확인"이라고 적힌 곳은 실제로 해 보고 확인해야 합니다.</p>']
    for letter, name in SECTIONS:
        parts.append(f'<h2 class="sec">{letter}. {name}</h2><ul class="toc">')
        for p, _, title, supp in info:
            if p.stem[0] == letter:
                tag = '<span class="tag">보충</span>' if supp else ""
                parts.append(f'<li><a href="{p.stem}.html"><b>{p.stem}</b><span>{html.escape(title)}</span>{tag}</a></li>')
        parts.append("</ul>")
    parts.append('<h2 class="sec">인용에 대하여</h2><p class="note">수업에는 공개 배포된 마인크래프트 맵(ILLAGER SIEGE, 구라스마스, 커맨드 대소동, '
                 '잔디의 신, 베드락 탈출맵 3, 디멘션 컴프레서, Nether Invasion)의 명령어가 학습 목적으로 짧게 인용되어 있습니다. '
                 '각 맵과 코드의 저작권은 원 제작자에게 있으며, 이 저장소에는 맵 파일이 들어 있지 않습니다.</p>')
    (OUT / "index.html").write_text(page("마인크래프트 명령어 수업", "\n".join(parts)), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    print(len(info), "lessons built")

main()
