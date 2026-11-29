"""Locale detection and response message translation for the E-Hentai source."""
import re

from flask import has_request_context, request

try:
    import zhconv
except ImportError:
    zhconv = None


def to_hant(text):
    return zhconv.convert(text, "zh-tw") if zhconv and text else text


def request_locale():
    if not has_request_context():
        return "zh-Hans"
    fields = request.headers.get("User-Agent", "").split("/")
    language = fields[6].strip().lower() if len(fields) > 6 else ""
    region = fields[7].strip().upper() if len(fields) > 7 else ""
    choices = []
    if language:
        choices.append((2.0, language, region))
    for item in request.headers.get("Accept-Language", "").split(","):
        tag, _, suffix = item.partition(";")
        tag = tag.strip().replace("_", "-")
        if not tag:
            continue
        quality = 1.0
        match = re.search(r"q=([0-9.]+)", suffix)
        if match:
            try:
                quality = float(match.group(1))
            except ValueError:
                quality = 1.0
        choices.append((quality, tag, ""))
    for _, tag, item_region in sorted(choices, key=lambda item: item[0], reverse=True):
        tag = tag.lower()
        if tag.startswith("zh"):
            if tag in ("zh-hant", "zh-tw", "zh-hk", "zh-mo") or item_region in ("TW", "HK", "MO"):
                return "zh-Hant"
            return "zh-Hans"
        if tag.startswith("en"):
            return "en"
    return "zh-Hans"


_ZH = {
    "budget": "请求预算已耗尽",
    "coordination": "共享协调不可用",
    "inflight": "相同请求正在处理中",
    "download_budget": "下载超过字节预算",
    "invalid_param": "无效 {name}",
    "invalid_flag": "无效格式参数",
    "lvgl_invalid": "lvgl 必须为 8 或 9",
    "pixel_budget": "超过像素预算",
    "output_budget": "成品超过响应预算",
    "image_busy": "图片处理繁忙",
    "upstream_error": "上游请求或解析失败",
    "route_not_found": "未找到请求的资源",
    "method_not_allowed": "请求方法不允许",
    "http_error": "请求失败（HTTP {status}）",
    "internal_error": "服务器内部错误",
    "page_content": "无法获取页面内容",
    "server_error": "服务器错误：{detail}",
    "missing_keyword": "缺少搜索关键词参数 q",
    "invalid_page": "无效页码",
    "cursor_expired": "分页游标已过期，请从第一页重新搜索",
    "page_fetch": "无法获取第 {page} 页数据",
    "no_more": "第 {page} 页后没有更多数据",
    "search_failed": "无法获取搜索结果",
    "invalid_id": "无效的 ID 格式，应为 gid_token",
    "invalid_id_short": "无效的 ID 格式",
    "detail_failed": "无法获取画廊详情",
    "chapter_start": "章节编号必须从 1 开始",
    "chapter_missing": "章节不存在",
    "images_failed": "无法获取画廊图片列表",
    "cover_missing": "封面未找到",
    "cover_download": "封面下载失败",
    "page_missing": "页面不存在",
    "content_changed": "图片内容版本已变更，请重新获取章节列表",
    "image_url_missing": "图片地址缺失",
    "image_parse": "图片解析失败",
    "image_download": "图片下载失败",
    "preview_unavailable": "预览页不可用",
    "preview_missing": "预览页缺失图片页地址",
    "preview_parse": "预览页解析失败",
    "image_list_incomplete": "图片列表不完整，请重试",
    "invalid_image_page": "无效图片页 URL",
    "missing_url": "缺少 url",
    "invalid_crop": "无效裁剪参数",
    "invalid_crop_range": "无效裁剪范围",
    "part_label": "第 {number} 部分",
}

_EN = {
    "budget": "Request budget exhausted",
    "coordination": "Shared coordination state unavailable",
    "inflight": "An identical request is already in progress",
    "download_budget": "Download exceeds the byte budget",
    "invalid_param": "Invalid {name}",
    "invalid_flag": "Invalid format flag",
    "lvgl_invalid": "lvgl must be 8 or 9",
    "pixel_budget": "Pixel budget exceeded",
    "output_budget": "Output exceeds the response budget",
    "image_busy": "Image processing is busy",
    "upstream_error": "Upstream request or parsing failed",
    "route_not_found": "Requested resource not found",
    "method_not_allowed": "Method not allowed",
    "http_error": "Request failed (HTTP {status})",
    "internal_error": "Internal server error",
    "page_content": "Unable to fetch page content",
    "server_error": "Server error: {detail}",
    "missing_keyword": "Missing search keyword parameter q",
    "invalid_page": "Invalid page number",
    "cursor_expired": "Pagination cursor expired; restart from page 1",
    "page_fetch": "Unable to fetch page {page}",
    "no_more": "No more data after page {page}",
    "search_failed": "Unable to fetch search results",
    "invalid_id": "Invalid ID format (gid_token expected)",
    "invalid_id_short": "Invalid ID format",
    "detail_failed": "Unable to fetch gallery details",
    "chapter_start": "Chapter numbering starts at 1",
    "chapter_missing": "Chapter not found",
    "images_failed": "Unable to fetch the gallery image list",
    "cover_missing": "Cover not found",
    "cover_download": "Cover download failed",
    "page_missing": "Page not found",
    "content_changed": "Image content version changed; refresh the chapter list",
    "image_url_missing": "Image URL missing",
    "image_parse": "Image parsing failed",
    "image_download": "Image download failed",
    "preview_unavailable": "Preview page unavailable",
    "preview_missing": "Preview page has no image page URL",
    "preview_parse": "Preview page parsing failed",
    "image_list_incomplete": "Image list is incomplete; please retry",
    "invalid_image_page": "Invalid image page URL",
    "missing_url": "Missing url",
    "invalid_crop": "Invalid crop parameters",
    "invalid_crop_range": "Invalid crop range",
    "part_label": "Part {number}",
}


def tr(key, **kwargs):
    locale = request_locale()
    template = (_EN if locale == "en" else _ZH).get(key, _EN.get(key, key))
    text = template.format(**kwargs) if kwargs else template
    return to_hant(text) if locale == "zh-Hant" else text
