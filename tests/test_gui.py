"""yt_fetch_gui 的純邏輯測試（不建立 Tk 視窗，可在無顯示器環境執行）。"""

import importlib
import queue
from types import SimpleNamespace

import pytest


def test_import_does_not_open_window():
    """匯入模組不應建立 Tk 視窗（headless/CI 也能 import）"""
    module = importlib.import_module("yt_fetch_gui")
    assert hasattr(module, "launch")
    assert hasattr(module, "parse_form_values")


def test_detect_language(monkeypatch):
    from yt_fetch_gui import detect_language

    # 設定檔優先
    assert detect_language({"language": "en"}) == "en"
    assert detect_language({"language": "zh"}) == "zh"
    # 無設定 → 看系統語系
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    monkeypatch.delenv("LC_ALL", raising=False)
    assert detect_language({}) == "en"
    monkeypatch.setenv("LANG", "zh_TW.UTF-8")
    assert detect_language({}) == "zh"


def test_translations_have_same_keys():
    """中英文字典 key 必須一致，避免漏譯造成 KeyError 回退"""
    from yt_fetch_gui import TRANSLATIONS

    assert set(TRANSLATIONS["zh"]) == set(TRANSLATIONS["en"])


def test_parse_form_values_defaults():
    from yt_fetch_gui import parse_form_values

    params = parse_form_values({"channel": "@abc"})
    assert params["channel"] == "@abc"
    assert params["count"] == 5
    assert params["retries"] == 3
    assert params["include_shorts"] is False
    assert params["quality"] == "best"
    assert params["ratelimit"] == 0.0
    assert params["sleep_seconds"] == 0.0
    assert params["channels_file"] == ""
    assert params["title_include"] == ""
    assert params["date_after"] == ""
    assert params["min_duration"] == 0
    assert params["write_subs"] is False
    assert params["sub_langs"] == "zh-Hant,zh-Hans,en"


def test_parse_form_values_full():
    from yt_fetch_gui import parse_form_values

    params = parse_form_values(
        {
            "channel": "  https://youtube.com/@x  ",
            "count": "10",
            "retries": "5",
            "include_shorts": True,
            "quality": "720p",
            "ratelimit": "2.5",
            "sleep": "1",
            "title_include": "Python",
            "title_exclude": "Shorts",
            "date_after": "20260101",
            "date_before": "20261231",
            "min_duration": "300",
            "max_duration": "1800",
            "write_subs": True,
            "sub_langs": "zh-Hant,en",
        }
    )
    assert params["channel"] == "https://youtube.com/@x"
    assert params["count"] == 10
    assert params["retries"] == 5
    assert params["include_shorts"] is True
    assert params["quality"] == "720p"
    # cookies 不再由表單提供
    assert "cookies_from_browser" not in params
    assert "cookies_file" not in params
    assert params["ratelimit"] == 2.5
    assert params["sleep_seconds"] == 1.0
    assert params["title_include"] == "Python"
    assert params["title_exclude"] == "Shorts"
    assert params["date_after"] == "20260101"
    assert params["date_before"] == "20261231"
    assert params["min_duration"] == 300
    assert params["max_duration"] == 1800
    assert params["write_subs"] is True
    assert params["sub_langs"] == "zh-Hant,en"


def test_parse_form_values_requires_channel():
    from yt_fetch_gui import parse_form_values

    with pytest.raises(ValueError):
        parse_form_values({"channel": "   "})


def test_parse_form_values_allows_channels_file_without_channel():
    from yt_fetch_gui import parse_form_values

    params = parse_form_values({"channel": "   ", "channels_file": "channels.txt"})
    assert params["channel"] == ""
    assert params["channels_file"] == "channels.txt"


def test_apply_profile_to_values():
    from yt_fetch_gui import apply_profile_to_values

    values = {"quality": "best", "ratelimit": "", "sleep": ""}
    assert apply_profile_to_values("space_720p", values)["quality"] == "720p"
    low = apply_profile_to_values("low_480p", values)
    assert low["quality"] == "480p"
    assert low["ratelimit"] == "3"
    assert apply_profile_to_values("custom", values) == values


def test_format_run_report_single_and_batch():
    from yt_fetch_gui import format_run_report

    report = format_run_report(
        [{"title": "T", "id": "abc", "path": "C:/x.mp4", "duration": 60}],
        None,
        lang="zh",
    )
    assert "本次下載紀錄" in report
    assert "C:/x.mp4" in report

    batch_report = format_run_report(
        [],
        [{"channel": "@a", "status": "ok", "downloaded": 1, "error": None}],
        lang="en",
    )
    assert "Batch results" in batch_report
    assert "@a" in batch_report


def test_diagnose_error_message():
    from yt_fetch_gui import diagnose_error_message

    assert "cookies" in diagnose_error_message("failed to load cookies", "en").lower()
    assert "ffmpeg" in diagnose_error_message("postprocessor failed: ffmpeg missing", "en").lower()
    assert "磁碟" in diagnose_error_message("Permission denied", "zh")


def test_parse_form_values_rejects_bad_numbers():
    from yt_fetch_gui import parse_form_values

    with pytest.raises(ValueError):
        parse_form_values({"channel": "@x", "count": "abc"})
    with pytest.raises(ValueError):
        parse_form_values({"channel": "@x", "count": "0"})
    with pytest.raises(ValueError):
        parse_form_values({"channel": "@x", "ratelimit": "-1"})
    with pytest.raises(ValueError):
        parse_form_values({"channel": "@x", "date_after": "2026-01-01"})
    with pytest.raises(ValueError):
        parse_form_values({"channel": "@x", "min_duration": "900", "max_duration": "300"})


def test_parse_form_values_uses_english_errors():
    from yt_fetch_gui import parse_form_values

    with pytest.raises(ValueError) as exc:
        parse_form_values({"channel": "   "}, lang="en")
    assert "Enter a channel" in str(exc.value)

    with pytest.raises(ValueError) as exc:
        parse_form_values({"channel": "@x", "count": "abc"}, lang="en")
    assert "Number of videos must be an integer" in str(exc.value)


def test_gui_flag_parsed(monkeypatch):
    """--gui 旗標可被解析，且不會觸發互動輸入"""
    import yt_fetch

    monkeypatch.setattr("sys.argv", ["yt_fetch.py", "--gui"])
    args = yt_fetch.parse_args()
    assert args.gui is True
    assert not args.channel


def test_support_url_and_translations(monkeypatch):
    import yt_fetch_gui

    assert yt_fetch_gui.SUPPORT_URL == "https://ko-fi.com/SanHsien"
    for lang in ("zh", "en"):
        t = yt_fetch_gui.TRANSLATIONS[lang]
        assert t["menu_support"]
        assert t["link_support"]
        assert "{support_url}" in t["about_body"]

    opened = []
    monkeypatch.setattr(yt_fetch_gui.webbrowser, "open", lambda url: opened.append(url) or True)
    dummy = object.__new__(yt_fetch_gui.YtFetchGUI)
    dummy._open_support()
    assert opened == [yt_fetch_gui.SUPPORT_URL]


class _DummyVar:
    def __init__(self):
        self.value = None

    def set(self, value):
        self.value = value


def _make_worker_gui(yt_fetch_gui, logs, errors, results, lang="zh"):
    gui = object.__new__(yt_fetch_gui.YtFetchGUI)
    gui.log_queue = queue.Queue()
    gui.result_queue = queue.Queue()
    gui.progress_queue = queue.Queue()
    gui.update_queue = queue.Queue()
    gui.root = SimpleNamespace(after=lambda *_args: None)
    gui.start_btn = SimpleNamespace(configure=lambda **_kwargs: None)
    gui.status_var = _DummyVar()
    gui.progress_var = _DummyVar()
    gui.progress_text_var = _DummyVar()
    gui.progress_var.set(0.0)
    gui.progress_text_var.set(yt_fetch_gui.form_text(lang, "progress_idle"))
    gui.lang = lang
    gui.current_downloaded = []
    gui.current_batch_results = None
    gui.t = lambda key, **kwargs: yt_fetch_gui.form_text(lang, key, **kwargs)
    gui._append_log = logs.append
    gui._append_result = results.append
    gui._show_error = errors.append
    return gui


@pytest.mark.parametrize(
    ("lang", "outcome", "expected_status", "expects_error"),
    [
        ("zh", "http_failure", "發生錯誤", True),
        ("en", "http_failure", "Error", True),
        ("zh", "nonzero_exit", "發生錯誤", True),
        ("en", "nonzero_exit", "Error", True),
        ("zh", "safe_exit", "已結束", False),
        ("en", "safe_exit", "Finished", False),
        ("zh", "no_op", "完成：本次下載 0 支", False),
        ("en", "no_op", "Done: downloaded 0", False),
        ("zh", "partial_success", "完成：本次下載 1 支", False),
        ("en", "partial_success", "Done: downloaded 1", False),
    ],
)
def test_worker_queue_distinguishes_exit_and_download_outcomes(
    monkeypatch, lang, outcome, expected_status, expects_error
):
    import yt_fetch
    import yt_fetch_gui

    logs = []
    errors = []
    results = []
    gui = _make_worker_gui(yt_fetch_gui, logs, errors, results, lang=lang)
    monkeypatch.setattr(yt_fetch, "managed_cookies_file", lambda: "")

    def fake_download(*_args, **_kwargs):
        if outcome == "http_failure":
            raise SystemExit("HTTP 403 at C:\\private\\secret.txt")
        if outcome == "nonzero_exit":
            raise SystemExit(1)
        if outcome == "safe_exit":
            raise SystemExit(0)
        if outcome == "no_op":
            return []
        return [{"title": "Synthetic success", "id": "synthetic", "path": "", "duration": 0}]

    monkeypatch.setattr(yt_fetch, "download_videos", fake_download)
    params = yt_fetch_gui.parse_form_values({"channel": "@synthetic"}, lang=lang)

    gui._run_download(params)
    gui._poll()

    assert gui.status_var.value == expected_status
    assert (errors != []) is expects_error
    if expects_error:
        safe_code = "non-zero" if outcome == "http_failure" else "1"
        diagnosis = yt_fetch_gui.diagnose_error_message(safe_code, lang)
        assert diagnosis in logs
        assert diagnosis in errors[0]
        assert gui.progress_var.value != 100.0
        assert gui.progress_text_var.value != yt_fetch_gui.form_text(lang, "progress_done")
        displayed = "\n".join(logs + errors)
        assert "HTTP 403" not in displayed
        assert "C:\\private\\secret.txt" not in displayed
    else:
        assert errors == []
        if outcome in ("no_op", "partial_success"):
            assert gui.progress_var.value == 100.0
            assert gui.progress_text_var.value == yt_fetch_gui.form_text(lang, "progress_done")


def _synthetic_batch_results(kind):
    success_item = {"title": "Synthetic success", "id": "ok", "path": "", "duration": 0}
    cases = {
        "failed_only": [
            {
                "channel": "@failed",
                "status": "fail",
                "downloaded": 0,
                "downloaded_items": [],
                "error": "SystemExit C:\\private\\secret.txt",
            }
        ],
        "fail_and_skipped": [
            {
                "channel": "@failed",
                "status": "fail",
                "downloaded": 0,
                "downloaded_items": [],
                "error": "SystemExit C:\\private\\secret.txt",
            },
            {
                "channel": "@skipped",
                "status": "skipped",
                "downloaded": 0,
                "downloaded_items": [],
                "error": "safe exit",
            },
        ],
        "ok_and_fail": [
            {
                "channel": "@ok",
                "status": "ok",
                "downloaded": 1,
                "downloaded_items": [success_item],
                "error": None,
            },
            {
                "channel": "@failed",
                "status": "fail",
                "downloaded": 0,
                "downloaded_items": [],
                "error": "failed",
            },
        ],
        "skipped_only": [
            {
                "channel": "@skipped",
                "status": "skipped",
                "downloaded": 0,
                "downloaded_items": [],
                "error": "safe exit",
            }
        ],
    }
    return cases[kind]


@pytest.mark.parametrize(
    ("lang", "batch_kind", "expected_status", "expects_error"),
    [
        ("zh", "failed_only", "發生錯誤", True),
        ("en", "failed_only", "Error", True),
        ("zh", "fail_and_skipped", "發生錯誤", True),
        ("en", "fail_and_skipped", "Error", True),
        ("zh", "ok_and_fail", "完成：本次下載 1 支", False),
        ("en", "ok_and_fail", "Done: downloaded 1", False),
        ("zh", "skipped_only", "完成：本次下載 0 支", False),
        ("en", "skipped_only", "Done: downloaded 0", False),
    ],
)
def test_batch_worker_queue_uses_batch_exit_code(
    monkeypatch, lang, batch_kind, expected_status, expects_error
):
    import yt_fetch
    import yt_fetch_gui

    logs = []
    errors = []
    results = []
    batch_results = _synthetic_batch_results(batch_kind)
    gui = _make_worker_gui(yt_fetch_gui, logs, errors, results, lang=lang)
    monkeypatch.setattr(yt_fetch, "managed_cookies_file", lambda: "")
    monkeypatch.setattr(yt_fetch, "read_channels_file", lambda _path: ["@synthetic"])
    monkeypatch.setattr(
        yt_fetch,
        "run_batch_download",
        lambda *_args, **_kwargs: batch_results,
    )
    params = yt_fetch_gui.parse_form_values(
        {"channel": " ", "channels_file": "synthetic.txt"}, lang=lang
    )

    gui._run_download(params)
    gui._poll()

    assert gui.status_var.value == expected_status
    assert gui.current_batch_results == batch_results
    diagnosis = yt_fetch_gui.diagnose_error_message("batch download failed", lang)
    if expects_error:
        assert errors
        assert gui.progress_var.value != 100.0
        assert gui.progress_text_var.value != yt_fetch_gui.form_text(lang, "progress_done")
        assert diagnosis in logs
        assert diagnosis in errors[0]
    else:
        assert errors == []
        assert gui.progress_var.value == 100.0
        assert gui.progress_text_var.value == yt_fetch_gui.form_text(lang, "progress_done")
        if batch_kind == "ok_and_fail":
            assert len(gui.current_downloaded) == 1
            assert len(results) == 1
    for result in batch_results:
        summary = f"{result['channel']}：{result['status']} ({result['downloaded']})"
        assert summary in logs
    displayed = "\n".join(logs + errors)
    assert "C:\\private\\secret.txt" not in displayed


@pytest.mark.parametrize("queued", [False, True])
@pytest.mark.parametrize(
    ("kind", "payload"),
    [
        ("exit", 1),
        ("error", "test error"),
        ("batch_done", {"downloaded": [], "batch": _synthetic_batch_results("failed_only")}),
    ],
)
def test_failure_overrides_file_progress(queued, kind, payload):
    import yt_fetch_gui

    gui = _make_worker_gui(yt_fetch_gui, [], [], [])
    gui._on_download_progress({"status": "finished"})
    if not queued:
        gui._poll()
        assert gui.progress_var.value == 100.0
    gui.result_queue.put((kind, payload))
    gui._poll()
    gui._poll()

    assert gui.status_var.value == gui.t("status_error")
    assert gui.progress_var.value == 0.0
    assert gui.progress_text_var.value == gui.t("status_error")
