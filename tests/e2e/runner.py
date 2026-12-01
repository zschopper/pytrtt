"""Real Qt driver with isolated paths; never run against installed games.

Only catalog/storage/discovery inputs are redirected. The bridge, inspection,
translation service, archive readers/writers and recovery code remain real.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import cast

import pytest
from PySide6.QtCore import QEventLoop, QPoint, QPointF, QSettings, Qt, QTimer
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
)

from pytrtt import application_paths, gui_support, qt_gui
from pytrtt.archives import transaction
from pytrtt.gui_diagnostics import hang_diagnostics
from pytrtt.gui_discovery import (
    InstallationCandidate,
    discover_epic_installations,
    discover_installations,
    discover_steam_installations,
    load_game_catalog,
)
from pytrtt.i18n import Translator
from pytrtt.packages.translation import TranslationCredit, serialize_translation_document
from pytrtt.services.translation import TranslationService
from tests.test_generic_translation import document, make_archive


class Fixture:
    """Small independent Bigfile/CINE/locals data and real store manifests."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.steam = root / "Steam"
        self.manifests = root / "Epic/Manifests"
        self.game = self.steam / "steamapps/common/Fixture Game"
        self.package = root / "translations/fixture-game/hu/translation.json"
        self.doc = document("fixture-game", "hu")
        self.manifest = self.steam / "steamapps/appmanifest_1234.acf"
        self.catalog = root / "catalog.json"
        if (root / "original.bin").is_file():
            self.original = (root / "original.bin").read_bytes()
            return
        self.game.parent.mkdir(parents=True)
        self.original = make_archive(self.game)
        self.package = root / "translations/fixture-game/hu/translation.json"
        self.package.parent.mkdir(parents=True)
        self.doc = document("fixture-game", "hu")
        self.write_package()
        self.manifests.mkdir(parents=True)
        self.manifest = self.steam / "steamapps/appmanifest_1234.acf"
        self.manifest.write_text(
            '"AppState" { "appid" "1234" "installdir" "Fixture Game" '
            '"buildid" "build-1" "StateFlags" "4" }',
            encoding="utf-8",
        )
        self.catalog = root / "catalog.json"
        self.catalog.write_text(
            json.dumps(
                [
                    {
                        "game_id": "fixture-game",
                        "display_name": "Fixture Game",
                        "steam_app_id": "1234",
                        "install_dir_name": "Fixture Game",
                        "translation_file": "translations/fixture-game/hu/translation.json",
                        "package_available": True,
                        "epic_catalog_namespace": "fixture",
                        "epic_catalog_item_id": "item",
                    }
                ]
            ),
            encoding="utf-8",
        )
        (root / "original.bin").write_bytes(self.original)

    def write_package(self) -> None:
        self.package.write_text(serialize_translation_document(self.doc), encoding="utf-8")

    def seed(self, chain: bool = False) -> Path:
        """Prepare installed-state preconditions through the real service."""
        service = TranslationService()
        transaction = self.root / "transactions/first"
        service.apply(service.plan(self.game, self.doc, package_dir=self.root), transaction)
        if chain:
            entry = replace(self.doc.menu[0].entries[0], source="Ação ő", translation="Patched UI")
            delta = replace(
                self.doc, menu=(replace(self.doc.menu[0], entries=(entry,)),), subtitles=()
            )
            transaction = self.root / "transactions/second"
            service.apply(service.plan(self.game, delta, package_dir=self.root), transaction)
        return transaction

    def revise(self) -> None:
        self.doc = replace(
            self.doc,
            menu=(
                replace(
                    self.doc.menu[0],
                    entries=(replace(self.doc.menu[0].entries[0], translation="New UI"),),
                ),
            ),
        )
        self.write_package()

    def archives(self) -> dict[str, bytes]:
        return {p.name: p.read_bytes() for p in self.game.iterdir() if p.is_file()}

    def add_epic(self) -> Path:
        game = self.root / "Epic/Fixture Game"
        make_archive(game)
        (game / "fixture.exe").write_bytes(b"synthetic launcher; never execute")
        (self.manifests / "fixture.item").write_text(
            json.dumps(
                {
                    "CatalogNamespace": "fixture",
                    "CatalogItemId": "item",
                    "InstallLocation": str(game),
                    "LaunchExecutable": "fixture.exe",
                    "AppName": "fixture",
                    "AppVersionString": "build-1",
                    "bIsIncompleteInstall": False,
                }
            ),
            encoding="utf-8",
        )
        return game


class Driver:
    """Observe DOM state; interact via real mouse/key events, not bridge calls."""

    def __init__(self, fixture: Fixture) -> None:
        self.fixture = fixture
        application = QApplication.instance() or QApplication(["pytrtt-e2e"])
        assert isinstance(application, QApplication)
        self.app = application
        self.app.setQuitOnLastWindowClosed(False)
        self.window: qt_gui.TranslationWindow
        self.events: list[dict[str, object]] = []
        self.inspection_events: list[str] = []
        self.keyboard = False
        self.open()

    def wait(self, predicate: Callable[[], bool], description: str, timeout: float = 20) -> None:
        deadline = time.monotonic() + timeout
        while not predicate():
            if time.monotonic() >= deadline:
                raise AssertionError(f"Timed out waiting for {description}")
            loop = QEventLoop()
            QTimer.singleShot(20, loop.quit)
            loop.exec()

    def js(self, expression: str) -> object:
        values: list[object] = []
        self.window.page.runJavaScript(
            f"JSON.stringify(({expression}) ?? null)",
            lambda value: values.append(value),
        )
        self.wait(lambda: bool(values), "JavaScript response")
        value = values[0]
        return json.loads(value) if isinstance(value, str) else None

    def open(self) -> None:
        settings = QSettings(str(self.fixture.root / "settings.ini"), QSettings.Format.IniFormat)
        self.window = qt_gui.TranslationWindow(Translator("en"), settings=settings)
        ready: list[bool] = []
        self.window.bridge.frontendReady.connect(lambda: ready.append(True))
        self.window.bridge.operationFinished.connect(
            lambda value: self.events.append(cast(dict[str, object], json.loads(value))),
        )
        self.window.bridge.operationStateReady.connect(self.inspection_events.append)
        self.window.show()
        self.wait(lambda: bool(ready), "frontend and actual WebChannel readiness")

    def click(self, selector: str, *, repeat: bool = False) -> None:
        quoted = json.dumps(selector)
        self.wait(
            lambda: bool(
                self.js(
                    f"(() => {{const e=document.querySelector({quoted}); return e && !e.disabled "
                    "&& e.getBoundingClientRect().width>0 && !e.closest('[inert]');})()"
                )
            ),
            selector,
        )
        if self.keyboard:
            self.tab_to(selector)
            self.key(Qt.Key.Key_Enter if selector == "#continue" else Qt.Key.Key_Space)
            return
        self.js(
            f"document.querySelector({quoted}).scrollIntoView({{block:'center',behavior:'instant'}})"
        )
        point = self.js(
            f"(() => {{const r=document.querySelector({quoted}).getBoundingClientRect();"
            "return [r.x+r.width/2,r.y+r.height/2];})()"
        )
        assert isinstance(point, list)
        QTest.mouseClick(
            self.window.centralWidget().focusProxy() or self.window.centralWidget(),
            Qt.MouseButton.LeftButton,
            pos=QPoint(int(point[0]), int(point[1])),
        )
        if repeat:
            QTest.mouseClick(
                self.window.centralWidget().focusProxy() or self.window.centralWidget(),
                Qt.MouseButton.LeftButton,
                pos=QPoint(int(point[0]), int(point[1])),
            )

    def key(
        self, key: Qt.Key, modifier: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier
    ) -> None:
        widget = self.window.centralWidget()
        QTest.keyClick(widget.focusProxy() or widget, key, modifier)

    def tab_to(self, selector: str) -> None:
        expression = f"document.activeElement.matches({json.dumps(selector)})"
        for _ in range(60):
            if self.js(expression) is True:
                self.key(Qt.Key.Key_Tab, Qt.KeyboardModifier.ShiftModifier)
                self.wait(lambda: self.js(expression) is not True, "reverse keyboard traversal")
                self.key(Qt.Key.Key_Tab)
                self.wait(lambda: self.js(expression) is True, "forward keyboard traversal")
                return
            self.key(Qt.Key.Key_Tab)
            assert not self.js("Boolean(document.activeElement.closest('[inert]'))")
        raise AssertionError(f"Keyboard cannot reach {selector}")

    def installations(self, index: int | None = 0) -> None:
        if self.js("document.querySelector('#welcome').classList.contains('active')"):
            self.click("#continue")
        self.click(".game-card")
        self.click("#continue")
        self.wait(
            lambda: (
                int(cast(int, self.js("document.querySelectorAll('.installation-card').length")))
                > index
                if index is not None
                else self.js("document.querySelector('#installation-status').textContent")
                == "No installation was found automatically."
            ),
            "installation cards",
        )

    def operations(self, index: int = 0) -> None:
        self.installations(index)
        self.click(f".installation-card:nth-child({index + 1})")
        self.inspect_selected()

    def inspect_selected(self) -> None:
        previous = len(self.inspection_events)
        self.click("#continue")
        self.wait(
            lambda: (
                len(self.inspection_events) > previous
                and self.js("document.querySelector('#operations').classList.contains('active')")
                is True
                and self.js("document.querySelectorAll('.operation-card').length") == 3
            ),
            "real backend inspection",
        )

    def available(self, action: str) -> bool:
        index = {"check": 1, "install": 2, "restore": 3}[action]
        return (
            self.js(f"!document.querySelector('.operation-card:nth-child({index})').disabled")
            is True
        )

    def start(self, action: str, *, repeat: bool = False) -> None:
        index = {"check": 1, "install": 2, "restore": 3}[action]
        self.click(f".operation-card:nth-child({index})")
        self.click("#continue", repeat=repeat)

    def result(self, action: str) -> str:
        previous_events = len(self.events)
        self.start(action)
        self.wait(
            lambda: (
                len(self.events) > previous_events
                and self.js("!document.querySelector('#result-summary').hidden") is True
            ),
            f"visible {action} result",
        )
        assert self.events
        return str(self.events[-1]["status"])

    def restart(self) -> None:
        self.click("#restart")
        self.wait(
            lambda: (
                self.js("document.querySelector('#games').classList.contains('active')") is True
                and self.js("document.querySelectorAll('.game-card.selected').length") == 0
            ),
            "wizard reset and cleared selection",
        )

    def capture(self, name: str) -> None:
        self.wait(
            lambda: (
                self.js(
                    "document.getAnimations().every(a => !a.pending && a.playState !== 'running')"
                )
                is True
            ),
            "settled frontend animations",
        )
        # A successfully closed window cannot produce animation frames. Its grab is
        # retained for diagnostics only, not treated as a visible-screen screenshot.
        if self.window.isVisible():
            self.js("""(() => {
                window.__e2eCaptureReady = false;
                requestAnimationFrame(() => requestAnimationFrame(() => {
                    window.__e2eCaptureReady = true;
                }));
                return true;
            })()""")
            self.wait(lambda: self.js("window.__e2eCaptureReady") is True, "rendered capture frame")
        self.window.grab().save(str(self.fixture.root / f"{name}.png"))
        (self.fixture.root / f"{name}.json").write_text(
            json.dumps(
                {
                    "events": self.events,
                    "window_visible": self.window.isVisible(),
                    "body": self.js("document.body.innerText"),
                    "layout": self.js("""(() => {
                      const controls = [...document.querySelectorAll(
                        '#continue,#back,#restart,#exit-application,#credits-button'
                      )].filter(e => !e.closest('[inert]') && e.getClientRects().length &&
                        getComputedStyle(e).visibility !== 'hidden').map(e => {
                          const r=e.getBoundingClientRect();
                          return {id:e.id,x:r.x,y:r.y,width:r.width,height:r.height};
                        });
                      const errors=[];
                      for (const r of controls) {
                        if(r.x<0 || r.y<0 || r.x+r.width>innerWidth+1 || r.y+r.height>innerHeight+1)
                          errors.push(`Outside viewport: ${r.id}`);
                      }
                      for(let i=0;i<controls.length;i++) for(let j=i+1;j<controls.length;j++) {
                        const a=controls[i],b=controls[j];
                        if(Math.min(a.x+a.width,b.x+b.width)>Math.max(a.x,b.x) &&
                           Math.min(a.y+a.height,b.y+b.height)>Math.max(a.y,b.y))
                          errors.push(`Overlap: ${a.id}, ${b.id}`);
                      }
                      return {controls,errors,width:innerWidth,height:innerHeight,
                        animations_running:document.getAnimations().some(
                          a => a.pending || a.playState === 'running'),
                        device_pixel_ratio:devicePixelRatio};
                    })()"""),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )


def configure(fixture: Fixture) -> None:
    """Restrict all path/discovery inputs to this synthetic sandbox."""
    root = fixture.root
    for name in (
        "LOCALAPPDATA",
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
        "XDG_CONFIG_HOME",
        "XDG_CACHE_HOME",
    ):
        os.environ[name] = str(root / "user" / name)
    application_paths.program_directory = lambda: root
    qt_gui.PROJECT_ROOT = root
    paths = pytest.MonkeyPatch()
    paths.setattr(qt_gui, "load_game_catalog", partial(load_game_catalog, fixture.catalog))
    paths.setattr(
        qt_gui,
        "discover_installations",
        partial(
            discover_installations,
            detectors=(
                partial(discover_steam_installations, steam_roots=(fixture.steam,)),
                partial(discover_epic_installations, manifest_roots=(fixture.manifests,)),
            ),
        ),
    )


class CommitGate:
    """Pause only after a real journaled target write, with a bounded watchdog."""

    def __init__(self, fixture: Fixture, *, crash: bool = False) -> None:
        self.entered = threading.Event()
        self.release = threading.Event()
        original = transaction._copy_to_target

        def copy(
            source: Path,
            target: Path,
            *,
            progress: Callable[[int, int, str], None] | None = None,
            message: str = "",
        ) -> None:
            # The original writer and journal are never replaced with synthetic results.
            original(source, target, progress=progress, message=message)
            if not self.entered.is_set():
                self.entered.set()
                (fixture.root / "commit-reached.json").write_text(
                    json.dumps(
                        {
                            "target": str(target),
                            "bytes_changed": target.read_bytes() != fixture.original,
                        }
                    )
                )
                if crash:
                    os._exit(86)
                if not self.release.wait(30):
                    raise TimeoutError("E2E commit gate was not released")

        transaction._copy_to_target = copy


def accept_native_dialogs(driver: Driver, release: threading.Event | None = None) -> QTimer:
    """Click real native recovery/safe-exit dialogs, including nested Qt loops."""
    timer = QTimer()

    def accept() -> None:
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, QMessageBox):
            for button in dialog.buttons():
                if dialog.buttonRole(button) in {
                    QMessageBox.ButtonRole.AcceptRole,
                    QMessageBox.ButtonRole.YesRole,
                }:
                    QTest.mouseClick(button, Qt.MouseButton.LeftButton)
                    if release is not None:
                        release.set()
                    return
        elif isinstance(dialog, QDialog):
            buttons: list[QPushButton] = list(dialog.findChildren(QPushButton))
            if buttons:
                QTest.mouseClick(buttons[0], Qt.MouseButton.LeftButton)

    timer.timeout.connect(accept)
    timer.start(20)
    return timer


def run(case: str, root: Path) -> None:
    with hang_diagnostics(root / f"hang-{os.getpid()}.log"):
        _run(case, root)


def _run(case: str, root: Path) -> None:
    fixture = Fixture(root)
    configure(fixture)
    if os.environ.get("PYTRTT_E2E_DEBUG") == "1":
        qt_gui.configure_debug_logging()
    backup: Path | None = None
    if case.startswith("04") or case.startswith("05"):
        tx = fixture.seed(chain=case.startswith("04"))
        journal = json.loads((tx / "journal.json").read_text())
        backup = tx / "backups" / journal["write_backups"][0]["backup_file"]
        if case.startswith("04"):
            fixture.revise()
        if case == "04-unreadable":
            fixture.package.write_text("not json")
        if case == "05-missing":
            backup.unlink()
        elif case == "05-corrupt":
            backup.write_bytes(b"corrupt")
        elif case == "05-foreign":
            journal["data_dir"] = str(root / "foreign")
            (tx / "journal.json").write_text(json.dumps(journal))
    if case == "03-installed-build":
        fixture.seed()
    if case in {"03-build", "03-installed-build"}:
        fixture.manifest.write_text(fixture.manifest.read_text().replace('"build-1"', '"wrong"'))
    elif case == "03-missing":
        fixture.package.unlink()
    elif case == "03-corrupt":
        fixture.package.write_text("not json")
    elif case == "03-source":
        content = bytearray((fixture.game / "bigfile.000").read_bytes())
        content[0x810] = ord("X")
        (fixture.game / "bigfile.000").write_bytes(content)
    before = fixture.archives()
    epic = fixture.add_epic() if case in {"02-multiple", "07-stale"} else None
    if case == "07-stale":
        assert epic is not None
        service = TranslationService()
        service.apply(
            service.plan(epic, fixture.doc, package_dir=root), root / "transactions/epic-seed"
        )
    if case in {"02-zero", "02-manual"}:
        fixture.manifest.unlink()
    if case == "02-manual":
        # Exercise Qt's real folder picker consistently; OS-shell dialogs need manual acceptance.
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_DontUseNativeDialogs)
    if case == "08-keyboard":
        fixture.doc = replace(
            fixture.doc, credits=(TranslationCredit("translation", ("Synthetic Translator",)),)
        )
        fixture.write_package()
    driver = Driver(fixture)
    try:
        if case == "06-recover":
            assert list((root / "transactions").rglob("journal.json"))
            timer = accept_native_dialogs(driver)
            QTimer.singleShot(0, driver.window.recover_interrupted_operations)
            driver.wait(
                lambda: all(
                    json.loads(p.read_text())["status"] == "restored"
                    for p in (root / "transactions").rglob("journal.json")
                ),
                "startup recovery of interrupted journal",
            )
            timer.stop()
            assert (fixture.game / "bigfile.000").read_bytes() == fixture.original
            driver.operations()
            assert driver.result("check") == "changes_available"
            driver.capture("final")
            (root / "result.json").write_text(json.dumps({"case": case, "passed": True}))
            return
        driver.keyboard = case == "08-keyboard"
        if case.startswith("08"):
            driver.click('[data-language="hu"]')
            driver.wait(lambda: driver.js("document.documentElement.lang") == "hu", "Hungarian UI")
            driver.click('[data-language="en"]')
        if case == "03-missing":
            driver.installations()
            assert driver.js("document.querySelector('.installation-card').disabled") is True
            assert fixture.archives() == before
            assert not (root / "transactions").exists()
            driver.capture("final")
            (root / "result.json").write_text(json.dumps({"case": case, "passed": True}))
            return
        if case == "02-zero":
            driver.installations(index=None)
            assert driver.js("document.querySelectorAll('.installation-card').length") == 0
            assert driver.js("document.querySelector('#continue').disabled") is True
            assert fixture.archives() == before
            driver.capture("final")
            (root / "result.json").write_text(json.dumps({"case": case, "passed": True}))
            return
        if case == "02-manual":
            driver.installations(index=None)
            chosen: list[bool] = []
            picker_timer = QTimer()

            def choose_folder() -> None:
                dialog = QApplication.activeModalWidget()
                if not isinstance(dialog, QFileDialog):
                    return
                if chosen:
                    box = dialog.findChild(QDialogButtonBox)
                    if box is not None:
                        for button in box.buttons():
                            if box.buttonRole(button) == QDialogButtonBox.ButtonRole.AcceptRole:
                                QTest.mouseClick(button, Qt.MouseButton.LeftButton)
                                return
                    return
                editor = dialog.findChild(QLineEdit, "fileNameEdit")
                if editor is None:
                    return
                chosen.append(True)
                QApplication.clipboard().setText(str(fixture.game))
                editor.setFocus()
                QTest.keyClick(editor, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
                QTest.keyClick(editor, Qt.Key.Key_V, Qt.KeyboardModifier.ControlModifier)
                QTest.keyClick(editor, Qt.Key.Key_Return)

            picker_timer.timeout.connect(choose_folder)
            picker_timer.start(20)
            try:
                driver.click("#browse-installation")
                driver.wait(
                    lambda: (
                        driver.js("document.querySelectorAll('.installation-card').length") == 1
                    ),
                    "folder picker returned custom installation",
                )
            finally:
                picker_timer.stop()
            assert chosen
            driver.inspect_selected()
        elif case == "07-stale":
            entered = threading.Event()
            release = threading.Event()
            original_worker = driver.window.bridge._inspect_worker

            def delayed_inspection(candidate: InstallationCandidate, generation: int) -> None:
                if candidate.path == fixture.game:
                    entered.set()
                    if not release.wait(30):
                        raise TimeoutError("Stale inspection gate was not released")
                original_worker(candidate, generation)

            monkeypatch = pytest.MonkeyPatch()
            monkeypatch.setattr(driver.window.bridge, "_inspect_worker", delayed_inspection)
            try:
                driver.installations(index=0)
                driver.click(".installation-card:nth-child(1)")
                driver.click("#continue")
                driver.wait(entered.is_set, "older Steam inspection held")
                driver.click("#back")
                driver.click(".installation-card:nth-child(2)")
                driver.inspect_selected()
                assert not driver.available("install") and driver.available("restore")
                newer = json.loads(driver.inspection_events[-1])["generation"]
                release.set()
                driver.wait(
                    lambda: len(driver.inspection_events) == 2, "older real response arrived last"
                )
                assert json.loads(driver.inspection_events[-1])["generation"] < newer
                # Flush a renderer round trip after the stale WebChannel signal.
                driver.js("document.body.textContent")
                assert not driver.available("install") and driver.available("restore")
            finally:
                release.set()
                monkeypatch.undo()
        else:
            driver.operations(index=1 if epic is not None else 0)
        if case == "06-crash":
            gate = CommitGate(fixture, crash=True)
            driver.start("install")
            driver.wait(lambda: gate.entered.is_set(), "crash after first actual target write")
            raise AssertionError("Crash hook returned instead of terminating the child")
        elif case == "07-duplicate":
            gate = CommitGate(fixture)
            driver.start("install", repeat=True)
            driver.wait(gate.entered.is_set, "single transaction held after repeated start")
            assert len(list((root / "transactions").rglob("journal.json"))) == 1
            gate.release.set()
            driver.wait(lambda: bool(driver.events), "single completed operation")
            assert len(driver.events) == 1
            assert driver.events[0]["status"] == "already_translated"
            assert len(list((root / "transactions").rglob("journal.json"))) == 1
        elif case == "07-rollback-failure":
            gate = CommitGate(fixture)
            driver.start("install")
            driver.wait(gate.entered.is_set, "real write before failed safe rollback")
            journals = list((root / "transactions").rglob("journal.json"))
            assert len(journals) == 1
            journal = json.loads(journals[0].read_text())
            damaged = journals[0].parent / "backups" / journal["write_backups"][0]["backup_file"]
            original_restore = gui_support.restore_translation

            def damage_before_restore(
                inspection: gui_support.InstallationInspection,
                *,
                transaction_roots: tuple[Path, ...] = (),
                progress: Callable[[int, int, str], None] | None = None,
            ) -> gui_support.InstallationInspection:
                damaged.write_bytes(b"deliberately damaged recovery payload")
                return original_restore(
                    inspection, transaction_roots=transaction_roots, progress=progress
                )

            monkeypatch = pytest.MonkeyPatch()
            monkeypatch.setattr(gui_support, "restore_translation", damage_before_restore)
            timer = accept_native_dialogs(driver, gate.release)
            try:
                QTimer.singleShot(0, driver.window.close)
                driver.wait(lambda: bool(driver.events), "failed rollback reported")
                assert driver.events[-1]["status"] == "error"
                assert driver.events[-1]["detail"]
                assert driver.window.isVisible()
                assert damaged.read_bytes() == b"deliberately damaged recovery payload"
                assert json.loads(journals[0].read_text())["status"] != "restored"
                assert (fixture.game / "bigfile.000").read_bytes() != fixture.original
            finally:
                gate.release.set()
                timer.stop()
                monkeypatch.undo()
        elif case == "07-stale":
            assert driver.result("restore") == "restored"
            assert epic is not None
            assert (epic / "bigfile.000").read_bytes() == fixture.original
            assert fixture.archives() == before
        elif case == "02-manual":
            assert driver.result("install") == "already_translated"
            driver.restart()
            driver.installations(index=None)
            chosen.clear()
            picker_timer.start(20)
            try:
                driver.click("#browse-installation")
                driver.wait(
                    lambda: (
                        driver.js("document.querySelectorAll('.installation-card').length") == 1
                    ),
                    "installed custom folder selected again",
                )
            finally:
                picker_timer.stop()
            driver.inspect_selected()
            assert driver.result("restore") == "restored"
            assert fixture.archives() == before
        elif case == "07-exit":
            gate = CommitGate(fixture)
            driver.start("install")
            driver.wait(gate.entered.is_set, "first write before safe exit")
            timer = accept_native_dialogs(driver, gate.release)
            QTimer.singleShot(0, driver.window.close)
            driver.wait(lambda: not driver.window.isVisible(), "safe rollback and window close")
            timer.stop()
            assert (fixture.game / "bigfile.000").read_bytes() == fixture.original
            journals = list((root / "transactions").rglob("journal.json"))
            assert len(journals) == 1
            assert json.loads(journals[0].read_text())["status"] == "restored"
        elif case == "zoom":
            view = driver.window.centralWidget()
            input_target = view.focusProxy()
            assert input_target is not None
            wheel = QWheelEvent(
                QPointF(100, 100),
                QPointF(100, 100),
                QPoint(),
                QPoint(0, 120),
                Qt.MouseButton.NoButton,
                Qt.KeyboardModifier.ControlModifier,
                Qt.ScrollPhase.ScrollUpdate,
                False,
            )
            QApplication.sendEvent(input_target, wheel)
            driver.key(Qt.Key.Key_Plus, Qt.KeyboardModifier.ControlModifier)
            driver.app.processEvents()
            assert driver.js("window.visualViewport.scale") == 1
            assert isinstance(view, qt_gui.FixedZoomWebEngineView)
            assert view.zoomFactor() == 1
        elif case == "01-install":
            assert driver.result("check") == "changes_available"
            assert fixture.archives() == before
            driver.restart()
            driver.operations()
            assert driver.result("install") == "already_translated"
            assert TranslationService().is_translation_installed(
                fixture.game, fixture.doc, package_dir=root
            )
            driver.capture("installed")
        elif case == "01-restore":
            assert not driver.available("install") and driver.available("restore")
            assert driver.result("restore") == "restored"
            assert fixture.archives() == {"bigfile.000": fixture.original}
            driver.restart()
            driver.operations()
            assert driver.available("install")
            assert driver.result("check") == "changes_available"
            assert list((root / "transactions").rglob("journal.json"))
        elif case.startswith("03"):
            assert not driver.available("install")
            assert fixture.archives() == before
            if case != "03-installed-build":
                assert not (root / "transactions").exists()
        elif case.startswith("04"):
            assert not driver.available("install") and driver.available("restore")
            assert driver.result("restore") == "restored"
            assert (fixture.game / "bigfile.000").read_bytes() == fixture.original
            journals = list((root / "transactions").rglob("journal.json"))
            assert len(journals) == 2
            for p in journals:
                assert json.loads(p.read_text())["status"] == "restored"
            driver.restart()
            if case == "04-unreadable":
                fixture.write_package()
            driver.operations()
            assert driver.available("install")
        elif case == "02-multiple":
            assert epic is not None
            assert driver.js("document.querySelectorAll('.installation-card').length") == 2
            assert driver.result("install") == "already_translated"
            assert fixture.archives() == before
            assert TranslationService().is_translation_installed(
                epic, fixture.doc, package_dir=root
            )
            driver.restart()
            driver.operations(index=1)
            assert not driver.available("install") and driver.available("restore")
            driver.click("#back")
            driver.click("#refresh-installations")
            driver.wait(
                lambda: (
                    driver.js(
                        "document.querySelector('.installation-card:nth-child(2)').classList.contains('selected')"
                    )
                    is True
                ),
                "Epic selection preserved",
            )
            driver.click(".installation-card:nth-child(1)")
            driver.inspect_selected()
            assert driver.available("install") and not driver.available("restore")
            assert fixture.archives() == before
        elif case.startswith("05"):
            if case in {"05-archive", "05-backup"}:
                assert driver.available("restore")
                assert backup is not None
                target = fixture.game / "bigfile.000" if case == "05-archive" else backup
                with target.open("ab") as stream:
                    stream.write(b"changed after inspection")
                changed = fixture.archives()
                payloads = {
                    path: path.read_bytes() for path in (root / "transactions").rglob("*.bin")
                }
                assert payloads
                assert driver.result("restore") == "error"
                assert fixture.archives() == changed
                assert all(path.read_bytes() == value for path, value in payloads.items())
            else:
                assert not driver.available("restore")
                assert fixture.archives() == before
        elif case == "02":
            driver.click("#back")
            driver.click("#refresh-installations")
            driver.wait(
                lambda: driver.js("!document.querySelector('#continue').disabled") is True,
                "selection preserved after refresh",
            )
            driver.click("#back")
            driver.click(".game-card")
            assert fixture.archives() == before
        elif case == "08-keyboard":
            assert driver.result("check") == "changes_available"
            driver.click("#credits-button")
            driver.wait(
                lambda: driver.js("document.querySelector('#credits-dialog').open") is True,
                "credits dialog opened by keyboard",
            )
            assert "Synthetic Translator" in str(
                driver.js("document.querySelector('#credits-list').textContent")
            )
            driver.click("#credits-close")
            driver.wait(
                lambda: driver.js("document.querySelector('#credits-dialog').open") is False,
                "credits dialog closed by keyboard",
            )
            driver.restart()
            driver.operations()
            assert driver.result("install") == "already_translated"
            driver.restart()
            driver.operations()
            assert driver.result("restore") == "restored"
            assert fixture.archives() == before
        elif case == "08":
            # A successful check intentionally hides the detail panel (detail="0").
            # Cause a real validation error after inspection to obtain diagnostics.
            with (fixture.game / "bigfile.000").open("r+b") as archive_stream:
                archive_stream.seek(0x810)
                archive_stream.write(b"X")
            assert driver.result("install") == "error"
            driver.click("#result-detail-panel summary")
            driver.click("#copy-result-detail")
            driver.wait(
                lambda: (
                    QApplication.clipboard().text()
                    == driver.js("document.querySelector('#result-detail').textContent")
                ),
                "clipboard diagnostics",
            )
            driver.restart()
            assert driver.js("document.querySelectorAll('.game-card.selected').length") == 0
        else:
            raise AssertionError(f"Unknown scenario {case}")
        driver.capture("final")
        (root / "result.json").write_text(json.dumps({"case": case, "passed": True}))
    except BaseException:
        driver.capture("failure")
        raise
    finally:
        timer = accept_native_dialogs(driver)
        driver.window.close()
        timer.stop()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]).resolve())
