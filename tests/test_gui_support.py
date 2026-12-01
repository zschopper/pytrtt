"""Read-only GUI support without creating a graphical display."""

import hashlib
import json
import logging
import struct
from contextlib import AbstractContextManager
from dataclasses import replace
from pathlib import Path

import pytest

from pytrtt.gui_discovery import (
    GameCatalogEntry,
    InstallationCandidate,
    discover_epic_installations,
    discover_installations,
    discover_steam_installations,
    load_game_catalog,
    local_config_installations,
    registry_steam_roots,
    validate_packaged_catalog,
)
from pytrtt.gui_presenter import operation_payload
from pytrtt.gui_support import (
    InstallationInspection,
    InstallationStatus,
    check_translation,
    find_interrupted_transactions,
    find_interrupted_transactions_in_roots,
    find_restorable_transaction,
    inspect_installation,
    restore_translation,
    run_translation_operation,
)
from pytrtt.packages.translation import (
    TranslationDocument,
    TranslationMetadata,
    serialize_translation_document,
)


def _entry() -> GameCatalogEntry:
    return GameCatalogEntry(
        game_id="fixture-game",
        display_name="Fixture Game",
        steam_app_id="1234",
        install_dir_name="Fixture Game",
        translation_file=Path("translations/fixture-game/hu.json"),
    )


def test_catalog_is_data_driven_and_contains_anniversary() -> None:
    games = load_game_catalog()
    anniversary = next(game for game in games if game.game_id == "tomb-raider-anniversary")
    assert anniversary.display_name == "Tomb Raider: Anniversary"
    assert anniversary.steam_app_id == "8000"
    assert anniversary.translation_file == Path(
        "translations/tomb-raider-anniversary/hu/translation.json"
    )

    ids = {game.game_id for game in games}
    assert "tomb-raider-legend-demo" in ids
    assert "shadow-of-the-tomb-raider-trial" in ids
    assert anniversary.package_available

    tomb_raider_2013 = next(game for game in games if game.game_id == "tomb-raider")
    assert tomb_raider_2013.translation_file == Path(
        "translations/tomb-raider/hu/steam-9573671.json"
    )
    assert tomb_raider_2013.epic_catalog_namespace == "caca23a0954f4c1aba1fdd7e277b81e2"
    assert tomb_raider_2013.epic_catalog_item_id == "ff45e0eabd0c48d6950e369c79c26823"
    rise = next(game for game in games if game.game_id == "rise-of-the-tomb-raider")
    assert rise.epic_catalog_namespace == "48ffecf4a89f4fd496817b0451384f39"
    assert rise.epic_catalog_item_id == "460088fc5e5045c0a67876fd10f7310b"
    shadow = next(game for game in games if game.game_id == "shadow-of-the-tomb-raider")
    assert shadow.epic_catalog_namespace == "4b5461ca8d1c488787b5200b420de066"
    assert shadow.epic_catalog_item_id == "a61625d8a2e04a4aaf033312c649616c"


def test_local_config_discovery_is_an_injectable_fake(tmp_path: Path) -> None:
    installation = tmp_path / "installed-game"
    installation.mkdir()
    config = tmp_path / "pytrtt.local.toml"
    config.write_text('[games.fixture-game]\ninstall_dir = "installed-game"\n', encoding="utf-8")

    assert local_config_installations((_entry(),), config) == (
        InstallationCandidate(_entry(), installation, "Local config"),
    )


def test_discovery_pipeline_combines_future_store_adapters_without_duplicates(
    tmp_path: Path,
) -> None:
    candidate = InstallationCandidate(_entry(), tmp_path / "game", "Steam")

    def steam(_games: tuple[GameCatalogEntry, ...]) -> tuple[InstallationCandidate, ...]:
        return (candidate,)

    def future_store(
        _games: tuple[GameCatalogEntry, ...],
    ) -> tuple[InstallationCandidate, ...]:
        return (replace(candidate, source="Future store"),)

    assert discover_installations((_entry(),), (steam, future_store)) == (candidate,)


def test_epic_discovery_uses_catalog_identity_and_complete_installation(tmp_path: Path) -> None:
    installation = tmp_path / "TombRaiderGOTYE"
    installation.mkdir()
    (installation / "TombRaider.exe").touch()
    manifests = tmp_path / "Manifests"
    manifests.mkdir()
    game = replace(
        _entry(),
        epic_catalog_namespace="fixture-namespace",
        epic_catalog_item_id="fixture-item",
    )
    (manifests / "installed.item").write_text(
        json.dumps(
            {
                "CatalogNamespace": "fixture-namespace",
                "CatalogItemId": "fixture-item",
                "InstallLocation": str(installation),
                "LaunchExecutable": "TombRaider.exe",
                "AppName": "fixture-app",
                "AppVersionString": "1.2.3",
                "bIsIncompleteInstall": False,
            }
        ),
        encoding="utf-8",
    )

    assert discover_epic_installations((game,), (manifests,)) == (
        InstallationCandidate(
            game,
            installation,
            "Epic Games",
            "1.2.3",
            "com.epicgames.launcher://apps/fixture-namespace%3Afixture-item%3Afixture-app?action=launch&silent=true",
        ),
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"bIsIncompleteInstall": True},
        {"CatalogItemId": "unknown-item"},
        {"LaunchExecutable": "missing.exe"},
        {"InstallLocation": ""},
    ],
)
def test_epic_discovery_ignores_incomplete_unknown_or_stale_manifests(
    tmp_path: Path, changes: dict[str, object]
) -> None:
    installation = tmp_path / "game"
    installation.mkdir()
    (installation / "game.exe").touch()
    manifests = tmp_path / "Manifests"
    manifests.mkdir()
    game = replace(
        _entry(),
        epic_catalog_namespace="fixture-namespace",
        epic_catalog_item_id="fixture-item",
    )
    manifest: dict[str, object] = {
        "CatalogNamespace": "fixture-namespace",
        "CatalogItemId": "fixture-item",
        "InstallLocation": str(installation),
        "LaunchExecutable": "game.exe",
        "bIsIncompleteInstall": False,
    }
    manifest.update(changes)
    (manifests / "ignored.item").write_text(json.dumps(manifest), encoding="utf-8")
    (manifests / "malformed.item").write_text("not json", encoding="utf-8")

    assert discover_epic_installations((game,), (manifests,)) == ()


def test_available_catalog_packages_are_self_consistent() -> None:
    project_root = Path(__file__).resolve().parents[1]
    assert validate_packaged_catalog(load_game_catalog(), project_root) == ()

    from pytrtt.packages.translation import parse_translation_document

    game = next(game for game in load_game_catalog() if game.game_id == "tomb-raider")
    package = parse_translation_document(
        (project_root / game.translation_file).read_text(encoding="utf-8")
    )
    assert package.metadata.build_id == "9573671"
    assert package.entry_identity == "record"
    assert package.runtime is not None


def test_packaged_catalog_reports_missing_and_mismatched_packages(tmp_path: Path) -> None:
    missing = GameCatalogEntry(
        "missing-game", "Missing", "1", "Missing", Path("translations/missing/hu.json"), True
    )
    mismatched = GameCatalogEntry(
        "expected-game", "Mismatch", "2", "Mismatch", Path("translations/mismatch/hu.json"), True
    )
    package = tmp_path / mismatched.translation_file
    package.parent.mkdir(parents=True)
    package.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "metadata": {
                    "game_id": "different-game",
                    "build_id": "1",
                    "source_language": "en",
                    "target_language": "hu",
                    "archive_format": "bigfile",
                    "archive_version": 1,
                },
                "menu": [],
                "subtitles": [],
                "fonts": [],
                "clear_subtitle_languages": [],
                "omit_subtitle_languages": [],
            }
        ),
        encoding="utf-8",
    )

    assert validate_packaged_catalog((missing, mismatched), tmp_path) == (
        "missing-game: translation package is missing",
        "expected-game: package metadata targets different-game",
    )


def test_packaged_catalog_rejects_unbound_translation_memories(tmp_path: Path) -> None:
    entry = replace(_entry(), package_available=True)
    package = tmp_path / entry.translation_file
    package.parent.mkdir(parents=True)
    package.write_text(
        serialize_translation_document(
            TranslationDocument(
                TranslationMetadata("fixture-game", "42", "en", "hu", "bigfile", 1),
                entry_identity="source_text",
            )
        ),
        encoding="utf-8",
    )

    assert validate_packaged_catalog((entry,), tmp_path) == (
        "fixture-game: translation memory must be bound to extracted records first",
    )


def test_safe_exit_restores_a_just_installed_translation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inspection = InstallationInspection(
        InstallationCandidate(_entry(), tmp_path / "game", "Manual"),
        InstallationStatus.CHANGES_AVAILABLE,
        tmp_path / "hu.json",
    )
    installed = replace(
        inspection,
        status=InstallationStatus.ALREADY_TRANSLATED,
        restore_path=tmp_path / "transaction",
    )
    restored = replace(installed, status=InstallationStatus.RESTORED)
    calls = []

    monkeypatch.setattr("pytrtt.gui_support.apply_translation", lambda *_args, **_kwargs: installed)

    def restore(*_args: object, **_kwargs: object) -> InstallationInspection:
        calls.append("restore")
        return restored

    monkeypatch.setattr("pytrtt.gui_support.restore_translation", restore)

    result, safe_exit_completed = run_translation_operation(
        inspection,
        "install",
        transaction_root=tmp_path / "transactions",
        transaction_roots=(tmp_path / "transactions",),
        safe_exit_requested=True,
    )

    assert result is restored
    assert safe_exit_completed
    assert calls == ["restore"]


def test_safe_exit_request_is_checked_after_install(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inspection = InstallationInspection(
        InstallationCandidate(_entry(), tmp_path / "game", "Manual"),
        InstallationStatus.CHANGES_AVAILABLE,
        tmp_path / "hu.json",
    )
    installed = replace(
        inspection,
        status=InstallationStatus.ALREADY_TRANSLATED,
        restore_path=tmp_path / "transaction",
    )
    restored = replace(installed, status=InstallationStatus.RESTORED)
    safe_exit_requested = False

    def install(*_args: object, **_kwargs: object) -> InstallationInspection:
        nonlocal safe_exit_requested
        safe_exit_requested = True
        return installed

    monkeypatch.setattr("pytrtt.gui_support.apply_translation", install)
    monkeypatch.setattr(
        "pytrtt.gui_support.restore_translation", lambda *_args, **_kwargs: restored
    )

    result, safe_exit_completed = run_translation_operation(
        inspection,
        "install",
        transaction_root=tmp_path / "transactions",
        transaction_roots=(tmp_path / "transactions",),
        safe_exit_requested=lambda: safe_exit_requested,
    )

    assert result is restored
    assert safe_exit_completed


@pytest.mark.parametrize("action", ["restore", "install"])
def test_failed_restore_is_returned_without_safe_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    inspection = InstallationInspection(
        InstallationCandidate(_entry(), tmp_path / "game", "Manual"),
        InstallationStatus.ALREADY_TRANSLATED,
        tmp_path / "hu.json",
        restore_path=tmp_path / "transaction",
    )
    failed = replace(inspection, status=InstallationStatus.ERROR, detail="restore failed")
    monkeypatch.setattr(
        "pytrtt.gui_support.apply_translation", lambda *_args, **_kwargs: inspection
    )
    monkeypatch.setattr("pytrtt.gui_support.restore_translation", lambda *_args, **_kwargs: failed)

    result, safe_exit_completed = run_translation_operation(
        inspection,
        action,
        transaction_root=tmp_path / "transactions",
        transaction_roots=(tmp_path / "transactions",),
        safe_exit_requested=True,
    )

    assert result is failed
    assert not safe_exit_completed


def test_steam_discovery_reads_default_and_additional_libraries(tmp_path: Path) -> None:
    steam = tmp_path / "Steam"
    additional = tmp_path / "Games"
    (steam / "steamapps").mkdir(parents=True)
    (additional / "steamapps/common/Fixture Game").mkdir(parents=True)
    (steam / "steamapps/libraryfolders.vdf").write_text(
        '"libraryfolders"\n{\n"0" { "path" "'
        + str(steam).replace("\\", "\\\\")
        + '" }\n"1" { "path" "'
        + str(additional).replace("\\", "\\\\")
        + '" }\n}\n',
        encoding="utf-8",
    )
    (additional / "steamapps/appmanifest_1234.acf").write_text(
        '"AppState"\n{\n"appid" "1234"\n"installdir" "Fixture Game"\n'
        '"buildid" "42"\n"StateFlags" "4"\n}\n',
        encoding="utf-8",
    )

    assert discover_steam_installations((_entry(),), (steam,)) == (
        InstallationCandidate(
            game=_entry(),
            path=additional / "steamapps/common/Fixture Game",
            source="Steam",
            build_id="42",
        ),
    )


def test_discovery_ignores_incomplete_or_missing_installations(tmp_path: Path) -> None:
    steamapps = tmp_path / "Steam/steamapps"
    steamapps.mkdir(parents=True)
    (steamapps / "appmanifest_1234.acf").write_text(
        '"AppState" { "appid" "1234" "installdir" "Fixture Game" "buildid" "42" "StateFlags" "2" }',
        encoding="utf-8",
    )
    assert discover_steam_installations((_entry(),), (tmp_path / "Steam",)) == ()


def test_manual_folder_must_exist_and_translation_package_must_be_available(
    tmp_path: Path,
) -> None:
    candidate = InstallationCandidate(_entry(), tmp_path / "missing", "Manual")
    result = inspect_installation(candidate, project_root=tmp_path)
    assert result.status is InstallationStatus.NOT_FOUND

    candidate = InstallationCandidate(_entry(), tmp_path / "game", "Manual")
    candidate.path.mkdir()
    result = inspect_installation(candidate, project_root=tmp_path)
    assert result.status is InstallationStatus.PACKAGE_UNAVAILABLE
    assert result.translation_path == tmp_path / _entry().translation_file


def test_unbound_translation_memory_is_not_reported_as_unknown_game_modifications(
    tmp_path: Path,
) -> None:
    game_dir = tmp_path / "game"
    game_dir.mkdir()
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    document = TranslationDocument(
        TranslationMetadata("fixture-game", "42", "en", "hu", "bigfile", 1),
        entry_identity="source_text",
    )
    package_path.write_text(serialize_translation_document(document), encoding="utf-8")
    candidate = InstallationCandidate(_entry(), game_dir, "Manual", "42")
    initial = inspect_installation(candidate, project_root=tmp_path)

    result = check_translation(initial)

    assert result.status is InstallationStatus.TRANSLATION_UNBOUND
    assert "bound to extracted records" in result.detail
    payload = operation_payload(result)
    assert not next(item for item in payload["operations"] if item["id"] == "install")["available"]


def test_unknown_translation_state_logs_the_validation_error(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    game_dir = tmp_path / "game"
    game_dir.mkdir()
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    package_path.write_text("{ malformed", encoding="utf-8")
    candidate = InstallationCandidate(_entry(), game_dir, "Steam", "42")
    inspection = inspect_installation(candidate, project_root=tmp_path)

    with caplog.at_level(logging.ERROR, logger="pytrtt.gui"):
        result = check_translation(inspection)

    assert result.status is InstallationStatus.UNKNOWN_MODIFIED
    assert "Translation validation failed" in caplog.text
    assert "JSONDecodeError" in caplog.text
    assert "Applied recovery journals at validation failure" in caplog.text
    assert "game=fixture-game" in caplog.text
    assert "build=42" in caplog.text
    assert "package=" in caplog.text
    assert "elapsed_seconds=" in caplog.text


@pytest.mark.parametrize("installed", [False, True])
@pytest.mark.parametrize("build_id", ["build-1", "wrong-build", ""])
def test_gui_checks_build_before_accepting_original_or_translated_state(
    tmp_path: Path, installed: bool, build_id: str
) -> None:
    from pytrtt.services.translation import TranslationService
    from tests.test_generic_translation import document, make_archive

    game_dir = tmp_path / "game"
    make_archive(game_dir)
    doc = document("fixture-game")
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    package_path.write_text(serialize_translation_document(doc), encoding="utf-8")
    service = TranslationService()
    if installed:
        build = service.plan(game_dir, doc, package_dir=package_path.parent)
        service.apply(build, tmp_path / "transaction")
    before = (game_dir / "bigfile.000").read_bytes()
    candidate = InstallationCandidate(_entry(), game_dir, "Steam", build_id)

    result = check_translation(inspect_installation(candidate, project_root=tmp_path))

    if build_id == "wrong-build":
        assert result.status is InstallationStatus.UNKNOWN_MODIFIED
        assert "different game build" in result.detail
        assert result.prepared is None
        payload = operation_payload(result)
        assert not next(op for op in payload["operations"] if op["id"] == "install")["available"]
    else:
        assert result.status is (
            InstallationStatus.ALREADY_TRANSLATED
            if installed
            else InstallationStatus.CHANGES_AVAILABLE
        )
    assert (game_dir / "bigfile.000").read_bytes() == before


@pytest.mark.parametrize("recovery", ["valid", "missing", "corrupt", "foreign", "modified"])
@pytest.mark.parametrize("locals_version", [1, 3])
def test_package_revision_only_offers_verified_recovery(
    tmp_path: Path, recovery: str, locals_version: int
) -> None:
    from pytrtt.config import parse_runtime_settings
    from pytrtt.services.translation import TranslationService
    from tests.test_generic_translation import document, make_archive, runtime_value

    game_dir = tmp_path / "game"
    original = make_archive(game_dir)
    old = document("fixture-game")
    if locals_version == 3:
        menu = struct.pack("<3IQ", 7, 0, 1, 20) + b"A\0"
        with (game_dir / "bigfile.000").open("r+b") as stream:
            stream.seek(12)
            stream.write(struct.pack("<I", len(menu)))
            stream.seek(0x800)
            stream.write(menu)
        original = (game_dir / "bigfile.000").read_bytes()
        settings = runtime_value()
        rules = settings["resource_types"]
        assert isinstance(rules, list)
        rules[0]["version"] = 3
        old = replace(old, runtime=parse_runtime_settings(settings))
    transaction = tmp_path / "transactions/install"
    service = TranslationService()
    service.apply(service.plan(game_dir, old, package_dir=tmp_path), transaction)
    revised = replace(
        old,
        menu=(
            replace(old.menu[0], entries=(replace(old.menu[0].entries[0], translation="New UI"),)),
        ),
    )
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    package_path.write_text(serialize_translation_document(revised), encoding="utf-8")
    journal = json.loads((transaction / "journal.json").read_text(encoding="utf-8"))
    backup = transaction / "backups" / journal["write_backups"][0]["backup_file"]
    if recovery == "missing":
        backup.unlink()
    elif recovery == "corrupt":
        data = backup.read_bytes()
        backup.write_bytes(bytes([data[0] ^ 1]) + data[1:])
    elif recovery == "foreign":
        journal["data_dir"] = str(tmp_path / "another-game")
        (transaction / "journal.json").write_text(json.dumps(journal), encoding="utf-8")
    elif recovery == "modified":
        with (game_dir / "bigfile.000").open("ab") as stream:
            stream.write(b"unrelated change")
    before = (game_dir / "bigfile.000").read_bytes()
    initial = inspect_installation(
        InstallationCandidate(_entry(), game_dir, "Steam", "build-1"), project_root=tmp_path
    )
    checked = check_translation(initial, transaction_roots=(transaction.parent,))
    operations = {op["id"]: op["available"] for op in operation_payload(checked)["operations"]}
    assert (game_dir / "bigfile.000").read_bytes() == before
    assert not operations["install"]
    if recovery != "valid":
        assert not operations["restore"]
        assert checked.restore_path is None
        return
    assert operations["restore"]
    assert checked.status.value == "recovery_available"
    assert checked.restore_path == transaction
    # Restoration must use the journal, not depend on the new package remaining readable.
    package_path.write_text("unreadable replacement package", encoding="utf-8")
    restored = restore_translation(checked, transaction_roots=(transaction.parent,))
    assert restored.status is InstallationStatus.RESTORED
    assert (game_dir / "bigfile.000").read_bytes() == original
    package_path.write_text(serialize_translation_document(revised), encoding="utf-8")
    assert check_translation(initial).status is InstallationStatus.CHANGES_AVAILABLE


def test_recovery_of_revised_package_unwinds_targeted_patch_chain(tmp_path: Path) -> None:
    from pytrtt.services.translation import TranslationService
    from tests.test_generic_translation import document, make_archive

    game_dir = tmp_path / "game"
    original = make_archive(game_dir)
    old = document("fixture-game")
    root = tmp_path / "transactions"
    first = root / "first"
    second = root / "second"
    service = TranslationService()
    service.apply(service.plan(game_dir, old, package_dir=tmp_path), first)
    patched_entry = replace(old.menu[0].entries[0], source="Ação ő", translation="Patched UI")
    delta = replace(old, menu=(replace(old.menu[0], entries=(patched_entry,)),), subtitles=())
    service.apply(service.plan(game_dir, delta, package_dir=tmp_path), second)
    revised = replace(
        old,
        menu=(
            replace(
                old.menu[0], entries=(replace(patched_entry, source="A", translation="New UI"),)
            ),
        ),
    )
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    package_path.write_text(serialize_translation_document(revised), encoding="utf-8")
    initial = inspect_installation(
        InstallationCandidate(_entry(), game_dir, "Steam", "build-1"), project_root=tmp_path
    )
    checked = check_translation(initial, transaction_roots=(root,))
    assert checked.restore_path == second
    restored = restore_translation(checked, transaction_roots=(root,))
    assert restored.status is InstallationStatus.RESTORED
    assert (game_dir / "bigfile.000").read_bytes() == original
    for transaction in (first, second):
        journal = json.loads((transaction / "journal.json").read_text(encoding="utf-8"))
        assert journal["status"] == "restored"
    assert check_translation(initial).status is InstallationStatus.CHANGES_AVAILABLE


@pytest.mark.parametrize("changed", ["archive", "backup"])
def test_restore_revalidates_content_changed_after_gui_check(tmp_path: Path, changed: str) -> None:
    from pytrtt.services.translation import TranslationService
    from tests.test_generic_translation import document, make_archive

    game_dir = tmp_path / "game"
    make_archive(game_dir)
    doc = document("fixture-game")
    transaction = tmp_path / "transactions/install"
    service = TranslationService()
    service.apply(service.plan(game_dir, doc, package_dir=tmp_path), transaction)
    package_path = tmp_path / _entry().translation_file
    package_path.parent.mkdir(parents=True)
    package_path.write_text(serialize_translation_document(doc), encoding="utf-8")
    initial = inspect_installation(
        InstallationCandidate(_entry(), game_dir, "Steam", "build-1"), project_root=tmp_path
    )
    checked = check_translation(initial, transaction_roots=(transaction.parent,))
    assert checked.restore_path == transaction
    journal = json.loads((transaction / "journal.json").read_text(encoding="utf-8"))
    target = (
        game_dir / "bigfile.000"
        if changed == "archive"
        else transaction / "backups" / journal["write_backups"][0]["backup_file"]
    )
    with target.open("ab") as stream:
        stream.write(b"unexpected change")
    before = (game_dir / "bigfile.000").read_bytes()
    result = restore_translation(checked, transaction_roots=(transaction.parent,))
    assert result.status is InstallationStatus.ERROR
    assert (game_dir / "bigfile.000").read_bytes() == before


class FakeRegistryKey:
    def __init__(self, values: dict[str, str]) -> None:
        self.values = values

    def __enter__(self) -> "FakeRegistryKey":
        return self

    def __exit__(self, *_args: object) -> None:
        return None


class FakeRegistry:
    HKEY_CURRENT_USER = 1
    HKEY_LOCAL_MACHINE = 2
    KEY_READ = 4
    KEY_WOW64_32KEY = 8

    def OpenKey(
        self, hive: int, path: str, _reserved: int, _access: int
    ) -> AbstractContextManager[object]:
        values = {
            (self.HKEY_CURRENT_USER, r"Software\Valve\Steam"): {
                "SteamPath": r"C:\Games\Steam",
                "SteamExe": r"C:\Games\Steam\steam.exe",
            },
            (self.HKEY_LOCAL_MACHINE, r"Software\Valve\Steam"): {
                "InstallPath": r"D:\Steam",
            },
        }
        if (hive, path) not in values:
            raise OSError("missing key")
        return FakeRegistryKey(values[hive, path])

    def QueryValueEx(self, key: object, name: str) -> tuple[object, int]:
        assert isinstance(key, FakeRegistryKey)
        if name not in key.values:
            raise OSError("missing value")
        return key.values[name], 1


def test_windows_registry_adds_unique_steam_installation_roots() -> None:
    assert registry_steam_roots(FakeRegistry()) == (
        Path(r"C:\Games\Steam"),
        Path(r"D:\Steam"),
    )


def test_restore_transaction_requires_matching_path_and_complete_file_hash(tmp_path: Path) -> None:
    game = tmp_path / "game"
    game.mkdir()
    data = b"translated"
    (game / "bigfile.000").write_bytes(data)
    root = tmp_path / "transactions"
    transaction = root / "tra/install"
    transaction.mkdir(parents=True)
    backup = transaction / "backups/ranges/000000.bin"
    backup.parent.mkdir(parents=True)
    backup.write_bytes(b"original range")
    (transaction / "journal.json").write_text(
        json.dumps(
            {
                "status": "applied",
                "data_dir": str(game.resolve()),
                "files": {
                    "bigfile.000": {
                        "staged_sha256": hashlib.sha256(data).hexdigest(),
                    }
                },
                "write_backups": [
                    {
                        "backup_file": "ranges/000000.bin",
                        "length": backup.stat().st_size,
                        "sha256": hashlib.sha256(backup.read_bytes()).hexdigest(),
                    }
                ],
                "restore_data": [],
            }
        ),
        encoding="utf-8",
    )
    assert find_restorable_transaction(game, (root,)) == transaction

    (game / "bigfile.000").write_bytes(b"modded")
    assert find_restorable_transaction(game, (root,)) is None


def test_restore_transaction_requires_recovery_payloads(tmp_path: Path) -> None:
    game = tmp_path / "game"
    game.mkdir()
    data = b"translated"
    (game / "bigfile.000").write_bytes(data)
    transaction = tmp_path / "transactions/tra/install"
    transaction.mkdir(parents=True)
    (transaction / "journal.json").write_text(
        json.dumps(
            {
                "status": "applied",
                "data_dir": str(game.resolve()),
                "files": {
                    "bigfile.000": {
                        "staged_sha256": hashlib.sha256(data).hexdigest(),
                    }
                },
                "write_backups": [
                    {
                        "backup_file": "ranges/missing.bin",
                        "length": 8,
                        "sha256": hashlib.sha256(b"original").hexdigest(),
                    }
                ],
                "restore_data": [],
            }
        ),
        encoding="utf-8",
    )

    assert find_restorable_transaction(game, (tmp_path / "transactions",)) is None


def test_interrupted_transactions_include_only_incomplete_file_writes(tmp_path: Path) -> None:
    root = tmp_path / "transactions"
    applying = root / "game/applying"
    restored = root / "game/restored"
    applying.mkdir(parents=True)
    restored.mkdir(parents=True)
    (applying / "journal.json").write_text(
        json.dumps({"status": "applying", "data_dir": str(tmp_path / "game")}),
        encoding="utf-8",
    )
    (restored / "journal.json").write_text(
        json.dumps({"status": "restored", "data_dir": str(tmp_path / "game")}),
        encoding="utf-8",
    )

    assert find_interrupted_transactions(root) == ((tmp_path / "game", applying),)


def test_interrupted_transaction_roots_are_deduplicated(tmp_path: Path) -> None:
    root = tmp_path / "transactions"
    applying = root / "game/applying"
    applying.mkdir(parents=True)
    (applying / "journal.json").write_text(
        json.dumps({"status": "applying", "data_dir": str(tmp_path / "game")}),
        encoding="utf-8",
    )

    assert find_interrupted_transactions_in_roots((root, root / "game")) == (
        (tmp_path / "game", applying),
    )


def test_discovery_retains_the_same_game_in_two_libraries(tmp_path: Path) -> None:
    first, second = tmp_path / "Steam-A", tmp_path / "Steam-B"
    for root in (first, second):
        (root / "steamapps/common/Fixture Game").mkdir(parents=True)
        (root / "steamapps/appmanifest_1234.acf").write_text(
            '"AppState" { "appid" "1234" "installdir" "Fixture Game" "StateFlags" "4" }',
            encoding="utf-8",
        )
    found = discover_steam_installations((_entry(),), (first, second))
    assert {item.path for item in found} == {
        first / "steamapps/common/Fixture Game",
        second / "steamapps/common/Fixture Game",
    }
