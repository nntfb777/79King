import argparse
import html as html_lib
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

BASE_URL = "https://79king.ai"
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".wrangler", ".github"}
ASSET_DIRS = ("css", "js", "images")
EXCLUDE_FROM_SITEMAP = {"_template-bai-viet.html", "bai-viet-mau.html", "dmca-validation.html"}

CATEGORY_LABELS = {
    "chuyen-muc": "Chuyên mục",
    "ho-tro": "Hỗ trợ",
    "huong-dan": "Hướng dẫn",
    "tin-tuc": "Tin tức",
    "ban-ca": "Bắn cá",
    "casino": "Casino",
    "da-ga": "Đá gà",
    "game-bai": "Game bài",
    "no-hu": "Nổ hũ",
    "the-thao": "Thể thao",
    "xo-so": "Xổ số",
}

SUBPAGE_HEADER_HTML = """<div id="header">
  <div class="hBox clearfix">
    <div class="logo">
      <a href="/index.html">
        <img
          src="/images/index/logo.webp"
          alt="Logo 79King chính thức"
        />
      </a>
    </div>
    <div class="hIm02">
      <a
        href="https://urlvn.net/79king"
        :href="kefuUrl || 'https://urlvn.net/79king'"
        target="_blank"
        rel="noopener"
        class="btn-cskh-247"
        aria-label="Chăm sóc khách hàng 24/7"
      >
        <span class="cskh-dot" aria-hidden="true"></span>
        <span class="cskh-label">CSKH 24/7</span>
      </a>
    </div>
  </div>
</div>"""

FOOTER_HTML = """<div id="footer">
      <div class="fBox">
        <nav class="footer-seo-links" aria-label="Liên kết hữu ích">
          <ul>
            <li>
              <a href="/ho-tro/ve-chung-toi.html" title="Về Chúng Tôi - 79King"
                >Về Chúng Tôi</a
              >
            </li>
            <li>
              <a
                href="/ho-tro/doi-tac-hop-tac.html"
                title="Đối Tác Hợp Tác 79King"
                >Đối Tác Hợp Tác</a
              >
            </li>
            <li>
              <a
                href="/ho-tro/huong-dan-gui-tien.html"
                title="Hướng Dẫn Gửi Tiền 79King"
                >Gửi Tiền Như Nào</a
              >
            </li>
            <li>
              <a
                href="/ho-tro/huong-dan-rut-tien.html"
                title="Hướng Dẫn Rút Tiền 79King"
                >Rút Tiền Như Nào</a
              >
            </li>
            <li>
              <a
                href="/ho-tro/lien-he.html"
                title="Liên Hệ Với Chúng Tôi - 79King"
                >Liên Hệ Với Chúng Tôi</a
              >
            </li>
          </ul>
        </nav>
        <!-- ĐẶT NGAY DƯỚI KHỐI ABOUT US -->
        <section
          class="after-about-extra"
          aria-label="Sản phẩm và thông tin 79King"
        >
          <div class="after-about-grid">
            <div class="after-about-col footer-col-about">
              <a
                href="/index.html"
                class="footer-about-logo"
                title="Trang chủ 79King"
              >
                <img
                  src="/images/index/logo.webp"
                  width="160"
                  height="59"
                  alt="Logo 79King chính thức"
                  loading="lazy"
                />
              </a>
              <p class="after-about-text">
                <strong>79king.ai</strong> là thương hiệu giải trí trực tuyến
                đăng ký hợp pháp tại Costa Rica, tuân thủ hiệp ước cờ bạc quốc
                tế và chứng nhận bảo mật GEOTRUST, mang đến hệ sinh thái Casino,
                Nổ hũ, Thể thao, Bắn cá, Game bài, Đá gà, Xổ số minh bạch cùng
                hỗ trợ 24/7.
              </p>
              <a
                href="//www.dmca.com/Protection/Status.aspx?ID=2b6e4c81-308f-4a93-a9a5-38aa3e474bbf"
                title="DMCA.com Protection Status"
                class="dmca-badge"
              >
                <img
                  src="https://images.dmca.com/Badges/dmca_protected_sml_120m.png?ID=2b6e4c81-308f-4a93-a9a5-38aa3e474bbf"
                  alt="DMCA.com Protection Status"
              /></a>
              <script src="https://images.dmca.com/Badges/DMCABadgeHelper.min.js"></script>
            </div>

            <div class="after-about-col footer-col-products">
              <h3 class="after-about-title">SẢN PHẨM 79KING</h3>
              <ul class="after-about-list">
                <li><a href="/chuyen-muc/casino.html">Casino 79King</a></li>
                <li><a href="/chuyen-muc/no-hu.html">Nổ hũ 79King</a></li>
                <li><a href="/chuyen-muc/the-thao.html">Thể thao 79King</a></li>
                <li><a href="/chuyen-muc/ban-ca.html">Bắn Cá 79King</a></li>
                <li><a href="/chuyen-muc/game-bai.html">Game bài 79King</a></li>
                <li><a href="/chuyen-muc/da-ga.html">Đá gà 79King</a></li>
                <li><a href="/chuyen-muc/xo-so.html">Xổ số 79King</a></li>
              </ul>
            </div>

            <div class="after-about-col footer-col-info">
              <h3 class="after-about-title">THÔNG TIN</h3>
              <p class="after-about-text">
                Địa chỉ: 135 Nguyễn Huệ, Phường Bến Nghé, Quận 1, TP. Hồ Chí
                Minh
              </p>
              <p class="after-about-text">
                Email: <a href="mailto:admin@79king.ai">admin@79king.ai</a>
              </p>
              <p class="after-about-text">
                <a href="/sitemap.xml">Sơ đồ trang web</a>
              </p>
              <p class="after-about-text">Thương hiệu: 79king.ai</p>
            </div>
          </div>
        </section>

        <div class="fImg"></div>
        <p>Copyright © 79KING.AI Reserved</p>
      </div>
    </div>"""


def collect_html_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*.html") if not any(part in SKIP_DIRS for part in p.parts)
    )


def build_page_index(root: Path, html_files: list[Path]) -> dict[str, str]:
    exact_map: dict[str, str] = {}
    name_candidates: dict[str, list[str]] = {}

    for p in html_files:
        rel_posix = p.relative_to(root).as_posix()
        root_url = f"/{rel_posix}"
        exact_map[rel_posix.lower()] = root_url
        name_candidates.setdefault(p.name.lower(), []).append(root_url)

    lookup: dict[str, str] = dict(exact_map)
    for fname, urls in name_candidates.items():
        if len(urls) == 1:
            lookup[fname] = urls[0]
        else:
            non_root = [u for u in urls if u.count("/") > 1]
            lookup[fname] = sorted(non_root)[-1] if non_root else sorted(urls)[0]
    return lookup


def compute_relative_href(from_file: Path, target_root_url: str, root: Path) -> str:
    target_abs = root / target_root_url.lstrip("/")
    return Path(os.path.relpath(target_abs, start=from_file.parent)).as_posix()


def format_path(target_root_url: str, current_file: Path, root: Path, mode: str) -> str:
    if mode == "root":
        return target_root_url
    return compute_relative_href(current_file, target_root_url, root)


def extract_page_meta(html_content: str, rel_posix: str) -> dict[str, str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html_content, flags=re.IGNORECASE | re.DOTALL)
    desc_m = re.search(
        r'<meta\b[^>]*\bname=["\']description["\'][^>]*\bcontent=["\']([^"\']*)["\']',
        html_content,
        flags=re.IGNORECASE,
    )
    h1_matches = re.findall(r"<h1\b[^>]*>(.*?)</h1>", html_content, flags=re.IGNORECASE | re.DOTALL)
    clean_h1 = re.sub(r"<[^>]+>", "", h1_matches[0]).strip() if h1_matches else ""
    clean_h1 = html_lib.unescape(re.sub(r"\s+", " ", clean_h1))

    title = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", title_m.group(1)))).strip() if title_m else ""
    desc = html_lib.unescape(desc_m.group(1)).strip() if desc_m else ""

    fallback_name = clean_h1 or (title.split("–")[0].split("|")[0].strip() if title else rel_posix)
    return {
        "title": title,
        "description": desc,
        "h1": clean_h1,
        "h1_count": str(len(h1_matches)),
        "name": fallback_name,
    }


def remove_existing_footers(html_str: str) -> str:
    html_str = re.sub(r"<footer\b[^>]*>.*?</footer>", "", html_str, flags=re.IGNORECASE | re.DOTALL)
    start_pat = re.compile(r'<div\b[^>]*\bid=["\']footer["\'][^>]*>', re.IGNORECASE)
    div_open_pat = re.compile(r"<div\b[^>]*>", re.IGNORECASE)
    div_close_pat = re.compile(r"</div\s*>", re.IGNORECASE)

    while True:
        m = start_pat.search(html_str)
        if not m:
            break
        depth = 1
        pos = m.end()
        end_idx = None
        tokens = sorted(
            [(t.start(), t.end(), "open") for t in div_open_pat.finditer(html_str, pos)]
            + [(t.start(), t.end(), "close") for t in div_close_pat.finditer(html_str, pos)],
            key=lambda x: x[0],
        )
        for t_start, t_end, kind in tokens:
            depth += 1 if kind == "open" else -1
            if depth == 0:
                end_idx = t_end
                break
        if end_idx is None:
            body_m = re.search(r"</body>", html_str[m.start() :], re.IGNORECASE)
            end_idx = m.start() + body_m.start() if body_m else len(html_str)
        html_str = html_str[: m.start()] + html_str[end_idx:]
    return html_str


def sync_footer_block(html_str: str) -> tuple[str, bool]:
    cleaned = remove_existing_footers(html_str)
    cleaned = re.sub(r"<!--\s*FOOTER ĐỒNG BỘ TRANG CHỦ\s*-->\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    body_close_match = re.search(r"(\s*</div>\s*)(</body>)", cleaned, re.IGNORECASE)
    if body_close_match:
        insert_pos = body_close_match.start(1)
        updated = (
            cleaned[:insert_pos].rstrip()
            + f"\n\n        <!-- FOOTER ĐỒNG BỘ TRANG CHỦ -->\n        {FOOTER_HTML}"
            + cleaned[insert_pos:]
        )
    elif re.search(r"</body>", cleaned, re.IGNORECASE):
        updated = re.sub(r"</body>", f"\n        {FOOTER_HTML}\n</body>", cleaned, count=1, flags=re.IGNORECASE)
    else:
        updated = cleaned.rstrip() + f"\n\n{FOOTER_HTML}\n"
    return updated, updated != html_str


def sync_subpage_header(html_str: str) -> tuple[str, bool]:
    start_pat = re.compile(r'<div\b[^>]*\bid=["\']header["\'][^>]*>', re.IGNORECASE)
    m = start_pat.search(html_str)
    if not m:
        return html_str, False
    div_open_pat = re.compile(r"<div\b[^>]*>", re.IGNORECASE)
    div_close_pat = re.compile(r"</div\s*>", re.IGNORECASE)
    depth = 1
    pos = m.end()
    end_idx = None
    tokens = sorted(
        [(t.start(), t.end(), "open") for t in div_open_pat.finditer(html_str, pos)]
        + [(t.start(), t.end(), "close") for t in div_close_pat.finditer(html_str, pos)],
        key=lambda x: x[0],
    )
    for t_start, t_end, kind in tokens:
        depth += 1 if kind == "open" else -1
        if depth == 0:
            end_idx = t_end
            break
    if end_idx is None:
        return html_str, False
    updated = html_str[: m.start()] + SUBPAGE_HEADER_HTML + html_str[end_idx:]
    return updated, updated != html_str

def ensure_hreflang_tags(html_str: str, expected_full_url: str, logs: list[str]) -> str:
    head_end = re.search(r"</head\s*>", html_str, flags=re.IGNORECASE)
    if not head_end:
        return html_str

    href_tags: list[str] = []
    if not re.search(r'<link\b[^>]*\bhreflang\s*=\s*["\']vi-VN["\']', html_str, flags=re.IGNORECASE):
        href_tags.append(f'    <link rel="alternate" hreflang="vi-VN" href="{expected_full_url}" />')
        logs.append(f"seo: thêm hreflang vi-VN -> {expected_full_url}")

    if not re.search(r'<link\b[^>]*\bhreflang\s*=\s*["\']x-default["\']', html_str, flags=re.IGNORECASE):
        href_tags.append(f'    <link rel="alternate" hreflang="x-default" href="{expected_full_url}" />')
        logs.append(f"seo: thêm hreflang x-default -> {expected_full_url}")

    if href_tags:
        pos = head_end.start()
        html_str = html_str[:pos] + "\n".join(href_tags) + "\n" + html_str[pos:]
    return html_str


def ensure_seo_head_tags(html_str: str, expected_full_url: str, meta: dict[str, str], logs: list[str]) -> str:
    html_str = ensure_hreflang_tags(html_str, expected_full_url, logs)
    head_end = re.search(r"</head\s*>", html_str, flags=re.IGNORECASE)
    if not head_end:
        return html_str

    additions: list[str] = []
    if not re.search(r'<link\b[^>]*\brel\s*=\s*["\']canonical["\']', html_str, flags=re.IGNORECASE):
        additions.append(f'    <link rel="canonical" href="{expected_full_url}" />')
        logs.append(f"seo: thêm canonical -> {expected_full_url}")

    if not re.search(r'<meta\b[^>]*\bproperty\s*=\s*["\']og:url["\']', html_str, flags=re.IGNORECASE):
        additions.append(f'    <meta property="og:url" content="{expected_full_url}" />')
        logs.append(f"seo: thêm og:url -> {expected_full_url}")

    if meta["title"] and not re.search(r'<meta\b[^>]*\bproperty\s*=\s*["\']og:title["\']', html_str, flags=re.IGNORECASE):
        safe_title = html_lib.escape(meta["title"], quote=True)
        additions.append(f'    <meta property="og:title" content="{safe_title}" />')
        logs.append("seo: thêm og:title")

    if meta["description"] and not re.search(
        r'<meta\b[^>]*\bproperty\s*=\s*["\']og:description["\']', html_str, flags=re.IGNORECASE
    ):
        safe_desc = html_lib.escape(meta["description"], quote=True)
        additions.append(f'    <meta property="og:description" content="{safe_desc}" />')
        logs.append("seo: thêm og:description")

    if additions:
        pos = head_end.start()
        html_str = html_str[:pos] + "\n".join(additions) + "\n" + html_str[pos:]
    return html_str


def add_lazy_loading_to_subpage_images(html_str: str, logs: list[str]) -> str:
    lazy_added = 0

    def _add_lazy(m: re.Match) -> str:
        nonlocal lazy_added
        tag = m.group(0)
        if re.search(r"\bloading\s*=", tag, flags=re.IGNORECASE):
            return tag
        if re.search(r"\bfetchpriority\s*=\s*[\"']high[\"']", tag, flags=re.IGNORECASE):
            return tag
        lazy_added += 1
        if tag.endswith("/>"):
            return tag[:-2] + ' loading="lazy" />'
        return tag[:-1] + ' loading="lazy">'

    updated = re.sub(r"<img\b[^>]*>", _add_lazy, html_str, flags=re.IGNORECASE)
    if lazy_added:
        logs.append(f"img: thêm loading=\"lazy\" ({lazy_added} ảnh)")
    return updated


def process_html_file(
    file_path: Path,
    root: Path,
    page_map: dict[str, str],
    mode: str,
    sync_footer: bool,
    sync_header: bool,
) -> tuple[str, list[str], dict[str, str]]:
    logs: list[str] = []
    html_str = file_path.read_text(encoding="utf-8")
    rel_posix = file_path.relative_to(root).as_posix()
    is_index = rel_posix == "index.html"
    expected_full_url = f"{BASE_URL}/" if is_index else f"{BASE_URL}/{rel_posix}"

    old_cskh = "https://telegram.me/CSKH24H79KING"
    new_cskh = "https://urlvn.net/79king"
    if old_cskh in html_str:
        html_str = html_str.replace(old_cskh, new_cskh)
        logs.append(f"cskh: đổi {old_cskh} -> {new_cskh}")

    bad_favicon = "https://79king.ai/images/index/favicon.png.png"
    good_favicon = "https://79king.ai/images/index/icon_192.png"
    if bad_favicon in html_str:
        html_str = html_str.replace(bad_favicon, good_favicon)
        logs.append(f"favicon: {bad_favicon} -> {good_favicon}")

    if sync_header and not is_index:
        html_str, header_changed = sync_subpage_header(html_str)
        if header_changed:
            logs.append("header: đã đồng bộ header trang con")

    if sync_footer:
        html_str, footer_changed = sync_footer_block(html_str)
        if footer_changed:
            logs.append('footer: đã cập nhật theo mẫu <div id="footer"> mới nhất')

    dirs_re = "|".join(re.escape(d) for d in ASSET_DIRS)
    asset_pat = re.compile(
        rf"""(?P<prefix>\b(?:href|src)\s*=\s*["'])(?P<val>(?:\.\./|/)*(?:{dirs_re})/[^"']+)(?P<suffix>["'])""",
        re.IGNORECASE,
    )

    def _fix_asset(m: re.Match) -> str:
        old_val = m.group("val")
        clean_rel = re.sub(rf"^(?:\.\./|/)+(?=(?:{dirs_re})/)", "", old_val, flags=re.IGNORECASE)
        new_val = format_path(f"/{clean_rel}", file_path, root, mode)
        if new_val != old_val:
            logs.append(f"asset: {old_val} -> {new_val}")
        return f"{m.group('prefix')}{new_val}{m.group('suffix')}"

    html_str = asset_pat.sub(_fix_asset, html_str)

    link_pat = re.compile(
        r"""(?P<prefix>\bhref\s*=\s*["'])(?P<val>(?!https?://|//|mailto:|tel:|#)(?:\.\./|/)*[a-zA-Z0-9_./-]+\.html)(?P<anchor>#[^"']*)?(?P<suffix>["'])""",
        re.IGNORECASE,
    )

    def _fix_link(m: re.Match) -> str:
        old_val = m.group("val")
        anchor = m.group("anchor") or ""
        clean_key = re.sub(r"^(?:\.\./|/)+", "", old_val).lower()
        if clean_key in page_map:
            new_val = format_path(page_map[clean_key], file_path, root, mode)
            if new_val != old_val:
                logs.append(f"link: {old_val} -> {new_val}{anchor}")
            return f"{m.group('prefix')}{new_val}{anchor}{m.group('suffix')}"
        return m.group(0)

    html_str = link_pat.sub(_fix_link, html_str)

    meta = extract_page_meta(html_str, rel_posix)
    html_str = ensure_seo_head_tags(html_str, expected_full_url, meta, logs)

    canon_pat = re.compile(
        r"""(<link\b[^>]*\brel\s*=\s*["']canonical["'][^>]*\bhref\s*=\s*["'])([^"']+)(["'][^>]*>)""",
        re.IGNORECASE,
    )

    def _fix_canon(m: re.Match) -> str:
        if m.group(2) != expected_full_url:
            logs.append(f"canonical: {m.group(2)} -> {expected_full_url}")
        return f"{m.group(1)}{expected_full_url}{m.group(3)}"

    html_str = canon_pat.sub(_fix_canon, html_str)

    og_pat = re.compile(
        r"""(<meta\b[^>]*\bproperty\s*=\s*["']og:url["'][^>]*\bcontent\s*=\s*["'])([^"']+)(["'][^>]*>)""",
        re.IGNORECASE,
    )

    def _fix_og(m: re.Match) -> str:
        if m.group(2) != expected_full_url:
            logs.append(f"og:url: {m.group(2)} -> {expected_full_url}")
        return f"{m.group(1)}{expected_full_url}{m.group(3)}"

    html_str = og_pat.sub(_fix_og, html_str)

    ld_pat = re.compile(
        r"""(<script\b[^>]*type\s*=\s*["']application/ld\+json["'][^>]*>)(.*?)(</script>)""",
        re.IGNORECASE | re.DOTALL,
    )
    category_dirs = {"ban-ca", "casino", "da-ga", "game-bai", "no-hu", "the-thao", "xo-so"}
    for m in ld_pat.finditer(html_str):
        raw_block = m.group(2).strip()
        try:
            parsed = json.loads(raw_block)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict) and parsed.get("@type") == "BreadcrumbList":
            steps = parsed.get("itemListElement")
            if isinstance(steps, list) and len(steps) >= 2:
                bc_changed = False
                if len(steps) >= 3 and isinstance(steps[1], dict):
                    parent_dir = file_path.parent.name
                    if parent_dir in category_dirs:
                        expected_cat_url = f"{BASE_URL}/chuyen-muc/{parent_dir}.html"
                        if steps[1].get("item") != expected_cat_url:
                            old_cat = steps[1].get("item")
                            steps[1]["item"] = expected_cat_url
                            logs.append(f"breadcrumb[1]: {old_cat} -> {expected_cat_url}")
                            bc_changed = True
                if isinstance(steps[-1], dict) and steps[-1].get("item") != expected_full_url:
                    old_bc = steps[-1].get("item")
                    steps[-1]["item"] = expected_full_url
                    logs.append(f"breadcrumb[-1]: {old_bc} -> {expected_full_url}")
                    bc_changed = True
                if bc_changed:
                    dumped = json.dumps(parsed, ensure_ascii=False, indent=8)
                    start_idx, end_idx = m.start(2), m.end(2)
                    html_str = html_str[:start_idx] + "\n" + dumped + "\n    " + html_str[end_idx:]
                    break

    if not is_index:
        html_str = add_lazy_loading_to_subpage_images(html_str, logs)

    return html_str, logs, extract_page_meta(html_str, rel_posix)


def generate_sitemap_xml(root: Path, html_files: list[Path]) -> str:
    today_str = date.today().isoformat()
    urls: list[str] = []
    for p in html_files:
        if p.name in EXCLUDE_FROM_SITEMAP:
            continue
        rel_posix = p.relative_to(root).as_posix()
        if rel_posix == "index.html":
            loc = f"{BASE_URL}/"
            priority = "1.0"
        else:
            loc = f"{BASE_URL}/{rel_posix}"
            priority = "0.8" if p.parent.name == "chuyen-muc" else "0.7"
        urls.append(
            f"  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{today_str}</lastmod>\n"
            f"    <priority>{priority}</priority>\n"
            f"  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def generate_ai_catalog_json(root: Path, html_files: list[Path], meta_map: dict[str, dict[str, str]]) -> str:
    entries: list[dict[str, object]] = [
        {
            "identifier": "urn:air:79king.ai:agent:landing",
            "displayName": "79King Official Landing Page",
            "type": "application/agent-card+json",
            "url": f"{BASE_URL}/",
            "description": meta_map.get("index.html", {}).get("description")
            or "Trang chủ cung cấp link truy cập tốc độ cao, tải app và hỗ trợ chính thức của 79King.",
            "representativeQueries": [
                "link vào 79king chính thức",
                "tải app 79king",
                "hỗ trợ cskh 79king",
            ],
        }
    ]

    for p in html_files:
        if p.name in EXCLUDE_FROM_SITEMAP:
            continue
        rel_posix = p.relative_to(root).as_posix()
        if rel_posix == "index.html":
            continue
        m = meta_map.get(rel_posix, {})
        slug_id = rel_posix.replace(".html", "").replace("/", ":")
        title_or_name = m.get("name") or rel_posix
        desc = m.get("description") or f"{title_or_name} tại 79King."
        entries.append(
            {
                "identifier": f"urn:air:79king.ai:page:{slug_id}",
                "displayName": title_or_name,
                "type": "application/agent-card+json",
                "url": urljoin(f"{BASE_URL}/", rel_posix),
                "description": desc,
                "representativeQueries": [title_or_name.lower(), f"{title_or_name.lower()} 79king"],
            }
        )

    payload = {
        "@context": "https://agenticresourcediscovery.org/context/v1",
        "identifier": "urn:air:79king.ai:catalog:main",
        "displayName": "79King",
        "type": "application/ai-catalog+json",
        "entries": entries,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def generate_llms_txt(root: Path, html_files: list[Path], meta_map: dict[str, dict[str, str]]) -> str:
    grouped: dict[str, list[tuple[str, str]]] = {}
    for p in html_files:
        if p.name in EXCLUDE_FROM_SITEMAP:
            continue
        rel_posix = p.relative_to(root).as_posix()
        if rel_posix == "index.html":
            continue
        folder = p.parent.name if p.parent != root else "root"
        label = meta_map.get(rel_posix, {}).get("name") or rel_posix
        grouped.setdefault(folder, []).append((label, f"{BASE_URL}/{rel_posix}"))

    lines = [
        "# 79King",
        "",
        "> 79King – Sân chơi giải trí trực tuyến với Casino, Bắn cá, Thể thao, Game bài, Đá gà, Nổ hũ và Xổ số.",
        "",
        "## Trang chủ",
        f"- [Trang chủ 79King]({BASE_URL}/)",
        "",
    ]

    ordered_folders = [
        "chuyen-muc",
        "ho-tro",
        "huong-dan",
        "tin-tuc",
        "no-hu",
        "ban-ca",
        "casino",
        "game-bai",
        "the-thao",
        "da-ga",
        "xo-so",
    ]
    seen_folders: set[str] = set()

    for folder in ordered_folders + sorted(grouped.keys()):
        if folder in seen_folders or folder not in grouped:
            continue
        seen_folders.add(folder)
        heading = CATEGORY_LABELS.get(folder, folder)
        lines.append(f"## {heading}")
        for label, full_url in grouped[folder]:
            lines.append(f"- [{label}]({full_url})")
        lines.append("")

    lines.extend(
        [
            "## Tài nguyên & Kênh chính thức",
            f"- [Sơ đồ trang web (sitemap.xml)]({BASE_URL}/sitemap.xml)",
            f"- [Danh mục AI (ai-catalog.json)]({BASE_URL}/ai-catalog.json)",
            "- [Kênh Telegram](https://telegram.me/vuanhacai_79king)",
            "",
        ]
    )
    return "\n".join(lines)


def audit_seo(html_files: list[Path], root: Path, meta_map: dict[str, dict[str, str]]) -> list[str]:
    warnings: list[str] = []
    seen_titles: dict[str, str] = {}
    seen_descs: dict[str, str] = {}

    for p in html_files:
        if p.name in EXCLUDE_FROM_SITEMAP:
            continue
        rel_posix = p.relative_to(root).as_posix()
        m = meta_map.get(rel_posix, {})
        title = m.get("title", "")
        desc = m.get("description", "")
        h1_count = int(m.get("h1_count", "0") or "0")

        if not title:
            warnings.append(f"{rel_posix}: thiếu thẻ <title>")
        elif len(title) > 70:
            warnings.append(f"{rel_posix}: <title> hơi dài ({len(title)} ký tự)")

        if not desc:
            warnings.append(f"{rel_posix}: thiếu meta description")
        elif len(desc) > 165:
            warnings.append(f"{rel_posix}: meta description hơi dài ({len(desc)} ký tự)")

        if h1_count == 0:
            warnings.append(f"{rel_posix}: thiếu thẻ <h1>")
        elif h1_count > 1:
            warnings.append(f"{rel_posix}: có {h1_count} thẻ <h1> (nên chỉ có 1)")

        if title:
            if title in seen_titles:
                warnings.append(f"{rel_posix}: trùng <title> với {seen_titles[title]}")
            else:
                seen_titles[title] = rel_posix

        if desc:
            if desc in seen_descs:
                warnings.append(f"{rel_posix}: trùng description với {seen_descs[desc]}")
            else:
                seen_descs[desc] = rel_posix

    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & tối ưu SEO toàn bộ site 79King.")
    parser.add_argument("--apply", action="store_true", help="Ghi thay đổi thực tế vào các file.")
    parser.add_argument("--mode", choices=["root", "relative"], default="root", help="Kiểu đường dẫn.")
    parser.add_argument("--no-footer", action="store_true", help="Không ghi đè khối footer.")
    parser.add_argument("--sync-header", action="store_true", help="Đồng bộ header cho các trang con.")
    parser.add_argument("--no-sitemap", action="store_true", help="Không cập nhật sitemap.xml.")
    parser.add_argument("--no-ai-files", action="store_true", help="Không cập nhật ai-catalog.json và llms.txt.")
    parser.add_argument("--audit", action="store_true", help="In danh sách cảnh báo SEO.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    html_files = collect_html_files(root)
    page_map = build_page_index(root, html_files)
    sync_footer = not args.no_footer

    print(
        f"Thư mục: {root}\n"
        f"Tổng file .html: {len(html_files)} | Mode: {args.mode} | "
        f"Header subpage: {'ON' if args.sync_header else 'OFF'} | Footer: {'ON' if sync_footer else 'OFF'}\n"
    )

    changed_html = 0
    meta_map: dict[str, dict[str, str]] = {}

    for file_path in html_files:
        rel_posix = file_path.relative_to(root).as_posix()
        original = file_path.read_text(encoding="utf-8")
        updated, logs, meta = process_html_file(
            file_path, root, page_map, args.mode, sync_footer, args.sync_header
        )
        meta_map[rel_posix] = meta

        if logs or updated != original:
            changed_html += 1
            tag = "[APPLY]" if args.apply else "[PREVIEW]"
            print(f"{tag} {rel_posix} ({len(logs)} mục)")
            for item in logs[:5]:
                print(f"   - {item}")
            if len(logs) > 5:
                print(f"   - ... +{len(logs) - 5} mục khác")
            if args.apply:
                file_path.write_text(updated, encoding="utf-8")

    if not args.no_sitemap:
        sitemap_path = root / "sitemap.xml"
        new_sitemap = generate_sitemap_xml(root, html_files)
        old_sitemap = sitemap_path.read_text(encoding="utf-8") if sitemap_path.exists() else ""
        if new_sitemap != old_sitemap:
            tag = "[APPLY]" if args.apply else "[PREVIEW]"
            print(f"\n{tag} sitemap.xml: cập nhật danh sách URL.")
            if args.apply:
                sitemap_path.write_text(new_sitemap, encoding="utf-8")

    if not args.no_ai_files:
        catalog_path = root / "ai-catalog.json"
        new_catalog = generate_ai_catalog_json(root, html_files, meta_map)
        old_catalog = catalog_path.read_text(encoding="utf-8") if catalog_path.exists() else ""
        if new_catalog != old_catalog:
            tag = "[APPLY]" if args.apply else "[PREVIEW]"
            print(f"{tag} ai-catalog.json: đồng bộ {len(html_files)} trang.")
            if args.apply:
                catalog_path.write_text(new_catalog, encoding="utf-8")

        llms_path = root / "llms.txt"
        new_llms = generate_llms_txt(root, html_files, meta_map)
        old_llms = llms_path.read_text(encoding="utf-8") if llms_path.exists() else ""
        if new_llms != old_llms:
            tag = "[APPLY]" if args.apply else "[PREVIEW]"
            print(f"{tag} llms.txt: cập nhật danh mục chuyên mục & bài viết.")
            if args.apply:
                llms_path.write_text(new_llms, encoding="utf-8")

    if args.audit:
        warnings = audit_seo(html_files, root, meta_map)
        print(f"\n[SEO AUDIT] Tìm thấy {len(warnings)} lưu ý:")
        for w in warnings:
            print(f"   ! {w}")

    print(f"\nHoàn tất: {changed_html}/{len(html_files)} file HTML có thay đổi.")
    if not args.apply:
        print("Chạy lại với --apply để áp dụng thay đổi.")


if __name__ == "__main__":
    main()