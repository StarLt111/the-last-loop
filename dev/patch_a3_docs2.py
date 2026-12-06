"""A3 documentation: changelog 1.2.0 and the README screenshot."""
import io
import sys

ENTRY = (
    "## [Unreleased]\n\nNothing yet. / 暂无。\n",
    "## [Unreleased]\n\nNothing yet. / 暂无。\n\n"
    "## [1.2.0] \u2014 2026-12-07\n\n"
    "### Added\n\n"
    "- Colour in the interface: the player, both adversaries and welded track each carry their own\n"
    "  attribute, the status line goes red when either car hunts, and the ending is green or red.\n"
    "  `colour(on).` / `colour(off).` and `LASTLOOP_COLOR` control it.\n"
    "- `dev/render_ansi.py` renders a captured ANSI session to PNG, and `dev/vt_probe.py` proves\n"
    "  what a console actually does with an escape sequence.\n\n"
    "### Changed\n\n"
    "- `lastloop.pl` no longer calls `ansi_format/3`: SWI only emits when it already believes the\n"
    "  stream is a terminal, so the game writes the sequences itself and decides from the\n"
    "  environment instead.\n\n"
    "### Fixed\n\n"
    "- the status line used to start with a newline inside the coloured span, which left the escape\n"
    "  code at the end of the previous line.\n\n"
    "### \u4e2d\u6587\n\n"
    "- \u754c\u9762\u52a0\u989c\u8272\uff1a\u73a9\u5bb6 / \u4e24\u4e2a\u5bf9\u624b / \u710a\u6b7b\u8f68\u9053\u5404\u6709\u989c\u8272\uff0c\u4efb\u4e00\u5bf9\u624b\u8fdb\u5165\u8ffd\u51fb\u65f6\u72b6\u6001\u884c\u53d8\u7ea2\uff0c\u7ed3\u5c40\u7eff\u8272\u6216\u7ea2\u8272\uff1b\n"
    "  `colour(on).`\u3001`colour(off).`\u3001`LASTLOOP_COLOR` \u53ef\u5f00\u5173\u3002\n"
    "- `dev/render_ansi.py` \u628a\u5e26 ANSI \u7684\u4f1a\u8bdd\u6e32\u67d3\u6210 PNG\uff1b`dev/vt_probe.py` \u8bc1\u660e\u63a7\u5236\u53f0\u5230\u5e95\u4f1a\u4e0d\u4f1a\u89e3\u6790\u8f6c\u4e49\u5e8f\u5217\u3002\n"
    "- \u4e0d\u518d\u7528 `ansi_format/3`\uff08\u5b83\u53ea\u5728\u5df2\u7ecf\u8ba4\u4e3a\u662f\u7ec8\u7aef\u65f6\u624d\u8f93\u51fa\uff09\uff0c\u6539\u7531\u6e38\u620f\u81ea\u5df1\u5199\u8f6c\u4e49\u5e8f\u5217\u5e76\u6309\u73af\u5883\u51b3\u5b9a\u5f00\u5173\u3002\n"
    "- \u4fee\u6389\u72b6\u6001\u884c\u5f00\u5934\u7684\u6362\u884c\u88ab\u5305\u8fdb\u989c\u8272\u533a\u95f4\u3001\u5bfc\u81f4\u8f6c\u4e49\u7801\u843d\u5728\u4e0a\u4e00\u884c\u672b\u5c3e\u7684\u95ee\u9898\u3002\n",
)

README = (
    "## \u5feb\u901f\u5f00\u59cb / Quick start\n",
    "![A coloured session](docs/images/session.png)\n\n## \u5feb\u901f\u5f00\u59cb / Quick start\n",
)


def apply(path, pairs):
    src = io.open(path, encoding='utf-8').read()
    for old, new in pairs:
        got = src.count(old)
        if got != 1:
            sys.exit('%s: anchor found %d times: %r' % (path, got, old[:60]))
        src = src.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(src)
    print('patched', path)


if __name__ == '__main__':
    apply('CHANGELOG.md', [ENTRY])
    apply('README.md', [README])
