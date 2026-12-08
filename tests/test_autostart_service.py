from __future__ import annotations

import logging
import tempfile
import unittest
from pathlib import Path

from app.services.autostart_service import (
    TASK_NAMESPACE,
    AutostartService,
    CommandResult,
    _parse_task_xml,
)


def _task_xml(
    command: str,
    run_level: str = "HighestAvailable",
    enabled: str = "true",
    execution_time_limit: str = "PT0S",
    multiple_instances: str = "IgnoreNew",
    disallow_start_if_on_batteries: str = "false",
    stop_if_going_on_batteries: str = "false",
) -> str:
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.3" xmlns="{TASK_NAMESPACE}">
  <Settings>
    <Enabled>{enabled}</Enabled>
    <ExecutionTimeLimit>{execution_time_limit}</ExecutionTimeLimit>
    <MultipleInstancesPolicy>{multiple_instances}</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>{disallow_start_if_on_batteries}</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>{stop_if_going_on_batteries}</StopIfGoingOnBatteries>
  </Settings>
  <Principals>
    <Principal id="Author">
      <RunLevel>{run_level}</RunLevel>
    </Principal>
  </Principals>
  <Actions Context="Author">
    <Exec>
      <Command>{command}</Command>
      <WorkingDirectory>C:\\Apps</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


class FakeRunner:
    def __init__(self, query_xml: str | None = None) -> None:
        self.query_xml = query_xml
        self.create_returncode = 0
        self.delete_returncode = 0
        self.calls: list[list[str]] = []
        self.created_xml: str | None = None

    def __call__(self, args: list[str]) -> CommandResult:
        self.calls.append(args)
        if args[0] == "/Query":
            if self.query_xml is None:
                return CommandResult(returncode=1)
            return CommandResult(
                returncode=0,
                stdout=self.query_xml.encode("utf-8"),
            )
        if args[0] == "/Create":
            self.created_xml = Path(args[2]).read_text(encoding="utf-16")
            return CommandResult(returncode=self.create_returncode)
        if args[0] == "/Delete":
            return CommandResult(returncode=self.delete_returncode)
        return CommandResult(returncode=1)


class AutostartServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp_dir.cleanup)
        self._exe = Path(self._temp_dir.name) / "Select-to-Copy.exe"
        self._exe.write_bytes(b"")
        logger_name = f"test_autostart_service_{id(self)}"
        self._logger = logging.getLogger(logger_name)
        self._logger.handlers.clear()
        self._logger.propagate = False

    def _create_service(
        self,
        runner: FakeRunner | None = None,
        *,
        elevated: bool = True,
        executable_path: Path | None | str = "default",
    ) -> AutostartService:
        if executable_path == "default":
            executable_path = self._exe
        return AutostartService(
            executable_path=executable_path,
            logger=self._logger,
            runner=runner,
            elevation_checker=lambda: elevated,
            user_id="TEST\\User",
        )

    def test_build_task_xml_defines_elevated_logon_task(self) -> None:
        service = self._create_service()

        xml = service._build_task_xml()

        self.assertIn("<RunLevel>HighestAvailable</RunLevel>", xml)
        self.assertIn("<LogonType>InteractiveToken</LogonType>", xml)
        self.assertIn("<LogonTrigger>", xml)
        self.assertIn(
            "<MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>",
            xml,
        )
        self.assertIn("<ExecutionTimeLimit>PT0S</ExecutionTimeLimit>", xml)
        self.assertIn(f"<Command>{self._exe}</Command>", xml)
        self.assertIn(f"<WorkingDirectory>{self._exe.parent}</WorkingDirectory>", xml)
        self.assertIn("<UserId>TEST\\User</UserId>", xml)

    def test_parse_task_xml_extracts_fields(self) -> None:
        task = _parse_task_xml(_task_xml(str(self._exe)))

        self.assertIsNotNone(task)
        assert task is not None
        self.assertEqual(str(self._exe), task.command)
        self.assertEqual("C:\\Apps", task.working_directory)
        self.assertEqual("HighestAvailable", task.run_level)
        self.assertTrue(task.enabled)
        self.assertEqual("PT0S", task.execution_time_limit)
        self.assertEqual("IgnoreNew", task.multiple_instances)
        self.assertFalse(task.disallow_start_if_on_batteries)
        self.assertFalse(task.stop_if_going_on_batteries)

    def test_parse_task_xml_rejects_xml_without_command(self) -> None:
        self.assertIsNone(_parse_task_xml("<Task></Task>"))

    def test_sync_skips_when_not_elevated(self) -> None:
        runner = FakeRunner()
        service = self._create_service(runner, elevated=False)

        result = service.sync(True)

        self.assertTrue(result.skipped)
        self.assertFalse(result.success)
        self.assertEqual([], runner.calls)

    def test_sync_skips_in_unsupported_mode(self) -> None:
        runner = FakeRunner()
        service = self._create_service(runner, executable_path=None)

        result = service.sync(True)

        self.assertTrue(result.skipped)
        self.assertFalse(result.success)
        self.assertEqual([], runner.calls)

    def test_sync_creates_task_when_enabled(self) -> None:
        runner = FakeRunner()
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.success)
        self.assertTrue(result.changed)
        self.assertEqual(["/Query", "/Create"], [call[0] for call in runner.calls])
        self.assertIsNotNone(runner.created_xml)
        assert runner.created_xml is not None
        self.assertIn("<RunLevel>HighestAvailable</RunLevel>", runner.created_xml)

    def test_sync_keeps_current_task(self) -> None:
        runner = FakeRunner(_task_xml(str(self._exe)))
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.success)
        self.assertFalse(result.changed)
        self.assertNotIn("/Create", [call[0] for call in runner.calls])

    def test_sync_recreates_task_for_other_executable(self) -> None:
        runner = FakeRunner(_task_xml("C:\\Other\\Select-to-Copy.exe"))
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.success)
        self.assertTrue(result.changed)
        self.assertIn("/Create", [call[0] for call in runner.calls])

    def test_sync_recreates_task_without_elevation(self) -> None:
        runner = FakeRunner(
            _task_xml(str(self._exe), run_level="LeastPrivilege")
        )
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.changed)
        self.assertIn("/Create", [call[0] for call in runner.calls])

    def test_sync_recreates_disabled_task(self) -> None:
        runner = FakeRunner(_task_xml(str(self._exe), enabled="false"))
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.changed)
        self.assertIn("/Create", [call[0] for call in runner.calls])

    def test_sync_recreates_task_with_installer_defaults(self) -> None:
        runner = FakeRunner(
            _task_xml(str(self._exe), execution_time_limit="PT72H")
        )
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.changed)
        self.assertIn("/Create", [call[0] for call in runner.calls])

    def test_sync_recreates_task_with_battery_restrictions(self) -> None:
        runner = FakeRunner(
            _task_xml(str(self._exe), disallow_start_if_on_batteries="true")
        )
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertTrue(result.changed)
        self.assertIn("/Create", [call[0] for call in runner.calls])

    def test_sync_deletes_task_when_disabled(self) -> None:
        runner = FakeRunner(_task_xml(str(self._exe)))
        service = self._create_service(runner)

        result = service.sync(False)

        self.assertTrue(result.success)
        self.assertTrue(result.changed)
        self.assertIn("/Delete", [call[0] for call in runner.calls])

    def test_sync_keeps_disabled_when_task_absent(self) -> None:
        runner = FakeRunner()
        service = self._create_service(runner)

        result = service.sync(False)

        self.assertTrue(result.success)
        self.assertFalse(result.changed)
        self.assertNotIn("/Delete", [call[0] for call in runner.calls])

    def test_sync_reports_create_failure(self) -> None:
        runner = FakeRunner()
        runner.create_returncode = 1
        service = self._create_service(runner)

        result = service.sync(True)

        self.assertFalse(result.success)
        self.assertFalse(result.skipped)

    def test_sync_reports_delete_failure(self) -> None:
        runner = FakeRunner(_task_xml(str(self._exe)))
        runner.delete_returncode = 1
        service = self._create_service(runner)

        result = service.sync(False)

        self.assertFalse(result.success)
        self.assertFalse(result.skipped)


if __name__ == "__main__":
    unittest.main()
