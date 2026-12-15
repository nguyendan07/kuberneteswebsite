#!/usr/bin/env python3
"""Make a Hugo build that is served from a sub-path (GitHub project Pages) work.

Usage: rewrite_links.py PUBLIC_DIR BASE_PATH FALLBACK_ORIGIN
  e.g. rewrite_links.py public /kuberneteswebsite https://kubernetes.io

The Hugo site emits many root-relative URLs ("/vi/docs/...", "/images/..."). Under
https://<user>.github.io/<repo>/ those miss the "/<repo>" prefix. For every
root-relative URL that does not already carry BASE_PATH:
  - the target exists in PUBLIC_DIR  -> BASE_PATH + url
  - the target does not exist        -> FALLBACK_ORIGIN + url (the page is not built
    here, e.g. a page not translated into Vietnamese, so send readers to the real site)

Only real tag attributes (href, src, srcset, poster, action, data-theme-src-*),
CSS url(...) and a few quoted asset paths in JS are touched. Code samples in page
text are left alone.
"""
import os
import re
import sys
from urllib.parse import unquote

ATTR = re.compile(
    r"""(?P<pre>\s(?P<name>href|src|srcset|poster|action|data-theme-src-light|data-theme-src-dark|style)\s*=\s*)"""
    r"""(?:"(?P<d>[^"]*)"|'(?P<s>[^']*)'|(?P<u>[^\s>"']+))""",
    re.I,
)
TAG = re.compile(r"<[A-Za-z][^<>]*>")
STYLE_BLOCK = re.compile(r"(<style\b[^>]*>)(.*?)(</style>)", re.I | re.S)
CSS_URL = re.compile(r"""url\(\s*(["']?)(/[^)"']*)\1\s*\)""")
DOUBLE = None  # set in Rewriter.__init__ (depends on BASE_PATH)
JS_ASSET = re.compile(r"""(["'])(/(?:images|css|js|fonts|favicons|icons)/[^"'\s]*)\1""")


class Rewriter:
    def __init__(self, public, base, fallback):
        self.public = os.path.abspath(public)
        self.base = base.rstrip("/")
        self.fallback = fallback.rstrip("/")
        self.cache = {}
        global DOUBLE
        DOUBLE = re.compile(r"^/[A-Za-z][A-Za-z-]*" + re.escape(self.base) + r"(/.*)$") if self.base else None
        self.stats = {"prefixed": 0, "fallback": 0, "files": 0}
        self.missing = {}

    def exists(self, url):
        path = unquote(re.split(r"[?#]", url, maxsplit=1)[0])
        if path not in self.cache:
            fs = os.path.normpath(os.path.join(self.public, path.lstrip("/")))
            ok = fs.startswith(self.public)
            if ok:
                if path.endswith("/") or os.path.isdir(fs):
                    ok = os.path.isfile(os.path.join(fs, "index.html"))
                else:
                    ok = os.path.isfile(fs)
            self.cache[path] = ok
        return self.cache[path]

    def fix(self, url):
        if not url.startswith("/") or url.startswith("//"):
            return url
        if self.base:
            # layouts/shortcodes/glossary_tooltip.html applies relLangURL twice, which with a
            # sub-path baseURL yields "/vi/<base>/vi/docs/...". Repair it to "<base>/vi/docs/...".
            m = DOUBLE.match(url)
            if m:
                url = m.group(1)
                return self.base + url if self.exists(url) else self.fallback + url
        if self.base and (url == self.base or url.startswith(self.base + "/")):
            # Already prefixed by Hugo. Keep it only if the target is part of this build;
            # otherwise (other languages, the English site) point at the real site.
            rest = url[len(self.base):] or "/"
            if self.exists(rest):
                return url
            self.stats["fallback"] += 1
            key = re.split(r"[?#]", rest, maxsplit=1)[0]
            self.missing[key] = self.missing.get(key, 0) + 1
            return self.fallback + rest
        if self.exists(url):
            self.stats["prefixed"] += 1
            return self.base + url
        self.stats["fallback"] += 1
        key = re.split(r"[?#]", url, maxsplit=1)[0]
        self.missing[key] = self.missing.get(key, 0) + 1
        return self.fallback + url

    def fix_srcset(self, value):
        parts = []
        for item in value.split(","):
            bits = item.strip().split(None, 1)
            if bits:
                bits[0] = self.fix(bits[0])
            parts.append(" ".join(bits))
        return ", ".join(parts)

    def fix_css(self, text):
        return CSS_URL.sub(lambda m: "url(%s%s%s)" % (m.group(1), self.fix(m.group(2)), m.group(1)), text)

    def fix_attr(self, m):
        name = m.group("name").lower()
        for g in ("d", "s", "u"):
            val = m.group(g)
            if val is not None:
                break
        if name == "srcset":
            new = self.fix_srcset(val)
        elif name == "style":
            new = self.fix_css(val)
        else:
            new = self.fix(val)
        if new == val:
            return m.group(0)
        if m.group("d") is not None:
            return '%s"%s"' % (m.group("pre"), new)
        if m.group("s") is not None:
            return "%s'%s'" % (m.group("pre"), new)
        return "%s%s" % (m.group("pre"), new)

    def fix_html(self, text):
        text = TAG.sub(lambda t: ATTR.sub(self.fix_attr, t.group(0)), text)
        return STYLE_BLOCK.sub(lambda m: m.group(1) + self.fix_css(m.group(2)) + m.group(3), text)

    def fix_js(self, text):
        def sub(m):
            url = m.group(2)
            if self.exists(url) and not url.startswith(self.base + "/"):
                self.stats["prefixed"] += 1
                url = self.base + url
            return m.group(1) + url + m.group(1)

        return JS_ASSET.sub(sub, text)

    def run(self):
        for d, _, files in os.walk(self.public):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                fn = {".html": self.fix_html, ".css": self.fix_css, ".js": self.fix_js}.get(ext)
                if not fn:
                    continue
                p = os.path.join(d, f)
                with open(p, encoding="utf-8", errors="surrogateescape") as fh:
                    old = fh.read()
                new = fn(old)
                if new != old:
                    with open(p, "w", encoding="utf-8", errors="surrogateescape") as fh:
                        fh.write(new)
                    self.stats["files"] += 1


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 2
    rw = Rewriter(argv[1], argv[2], argv[3])
    rw.run()
    print("rewrote %(files)d files: %(prefixed)d URLs prefixed, %(fallback)d sent to the fallback origin" % rw.stats)
    for url, n in sorted(rw.missing.items(), key=lambda kv: -kv[1])[:8]:
        print("  fallback x%d %s" % (n, url))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
