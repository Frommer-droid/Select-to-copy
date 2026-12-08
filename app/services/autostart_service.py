from __future__ import annotations

import codecs
import logging
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from app.config.app_config import APP_NAME, AUTOSTART_TASK_NAME

TASK_NAMESPACE = "http://schemas.microsoft.com/windows/2004/02/mit/task"
_TASK_NS = {"task": TASK_NAMESPACE}


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: bytes = b""
    stderr: bytes = b""


@dataclass(frozen=True)
class TaskDefinition:
    command: str
    working_directory: str
    run_level: str
    enabled: bool
    execution_time_limit: str = ""
    multiple_instances: str = ""
    disallow_start_if_on_batteries: bool = True
    stop_if_going_on_batteries: bool = True


@dataclass(frozen=True)
class AutostartResult:
    success: bool
    message: str
    changed: bool = False
    skipped: bool = False


def is_process_elevated() -> bool:
    if sys.platform != "win32":
        return False
    try:
        import ctypes

        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _decode_output(data: bytes) -> str:
    if data.startswith(codecs.BOM_UTF16_LE) or data.startswith(codecs.BOM_UTF16_BE):
        return data.decode("utf-16", errors="replace")
    if data.startswith(b"<\x00?\x00"):
        return data.decode("utf-16-le", errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp866", errors="replace")


def _strip_xml_declaration(text: str) -> str:
    stripped = text.lstrip()
    if not stripped.startswith("<?xml"):
        return stripped
    end = stripped.find("?>")
    if end == -1:
        return stripped
    return stripped[end + 2 :].lstrip()


def _escape_xml(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.casefold() != "false"


def _parse_task_xml(xml_text: str) -> TaskDefinition | None:
    try:
        root = ET.fromstring(_strip_xml_declaration(xml_text))
    except ET.ParseError:
        return None

    command = root.findtext(
        ".//task:Actions/task:Exec/task:Command",
        namespaces=_TASK_NS,
    )
    if not command:
        return None

    working_directory = (
        root.findtext(
            ".//task:Actions/task:Exec/task:WorkingDirectory",
            namespaces=_TASK_NS,
        )
        or ""
    )
    run_level = (
        root.findtext(
            ".//task:Principals/task:Principal/task:RunLevel",
            namespaces=_TASK_NS,
        )
        or ""
    )
    enabled_text = root.findtext(
        ".//task:Settings/task:Enabled",
        namespaces=_TASK_NS,
    )
    enabled = enabled_text is None or enabled_text.casefold() != "false"
    execution_time_limit = (
        root.findtext(
            ".//task:Settings/task:ExecutionTimeLimit",
            namespaces=_TASK_NS,
        )
        or ""
    )
    multiple_instances = (
        root.findtext(
            ".//task:Settings/task:MultipleInstancesPolicy",
            namespaces=_TASK_NS,
        )
        or ""
    )
    disallow_start_if_on_batteries = _parse_bool(
        root.findtext(
            ".//task:Settings/task:DisallowStartIfOnBatteries",
            namespaces=_TASK_NS,
        ),
        default=True,
    )
    stop_if_going_on_batteries = _parse_bool(
        root.findtext(
            ".//task:Settings/task:StopIfGoingOnBatteries",
            namespaces=_TASK_NS,
        ),
        default=True,
    )

    return TaskDefinition(
        command=command,
        working_directory=working_directory,
        run_level=run_level,
        enabled=enabled,
        execution_time_limit=execution_time_limit,
        multiple_instances=multiple_instances,
        disallow_start_if_on_batteries=disallow_start_if_on_batteries,
        stop_if_going_on_batteries=stop_if_going_on_batteries,
    )


class AutostartService:
    def __init__(
        self,
        executable_path: Path | None,
        logger: logging.Logger,
        task_name: str = AUTOSTART_TASK_NAME,
        *,
        runner: Callable[[list[str]], CommandResult] | None = None,
        elevation_checker: Callable[[], bool] | None = None,
        user_id: str | None = None,
    ) -> None:
        self._executable_path = executable_path.resolve() if executable_path else None
        self._logger = logger
        self._task_name = task_name
        self._runner = runner or self._run_schtasks
        self._elevation_checker = elevation_checker or is_process_elevated
        self._user_id = user_id or self._resolve_user_id()

    @property
    def task_name(self) -> str:
        return self._task_name

    def is_supported(self) -> bool:
        return (
            sys.platform == "win32"
            and self._executable_path is not None
            and self._executable_path.is_file()
        )

    def is_available(self) -> bool:
        return self.is_supported() and self._elevation_checker()

    def is_task_present(self) -> bool:
        return self._read_task() is not None

    def sync(self, enabled: bool) -> AutostartResult:
        if not self.is_supported():
            return AutostartResult(
                success=False,
                message="Автозагрузка доступна только для собранного приложения.",
                skipped=True,
            )
        if not self._elevation_checker():
            return AutostartResult(
                success=False,
                message="Для управления автозагрузкой требуются права администратора.",
                skipped=True,
            )

        task = self._read_task()
        if enabled:
            if task is not None and self._is_task_current(task):
                return AutostartResult(
                    success=True,
                    message="Задача автозагрузки уже настроена.",
                )
            if self._create_task():
                return AutostartResult(
                    success=True,
                    message="Задача автозагрузки создана.",
                    changed=True,
                )
            return AutostartResult(
                success=False,
                message="Не удалось создать задачу автозагрузки.",
            )

        if task is None:
            return AutostartResult(
                success=True,
                message="Задача автозагрузки отсутствует.",
            )
        if self._delete_task():
            return AutostartResult(
                success=True,
                message="Задача автозагрузки удалена.",
                changed=True,
            )
        return AutostartResult(
            success=False,
            message="Не удалось удалить задачу автозагрузки.",
        )

    def _is_task_current(self, task: TaskDefinition) -> bool:
        if self._executable_path is None:
            return False
        if task.run_level.casefold() != "highestavailable":
            return False
        if not task.enabled:
            return False
        if (
            task.execution_time_limit
            and task.execution_time_limit.casefold() != "pt0s"
        ):
            return False
        if (
            task.multiple_instances
            and task.multiple_instances.casefold() != "ignorenew"
        ):
            return False
        if task.disallow_start_if_on_batteries:
            return False
        if task.stop_if_going_on_batteries:
            return False
        return os.path.normcase(os.path.abspath(task.command)) == os.path.normcase(
            str(self._executable_path)
        )

    def _read_task(self) -> TaskDefinition | None:
        result = self._runner(["/Query", "/TN", self._task_name, "/XML"])
        if result.returncode != 0:
            return None
        return _parse_task_xml(_decode_output(result.stdout))

    def _create_task(self) -> bool:
        if self._executable_path is None:
            return False

        temp_path = (
            Path(tempfile.gettempdir())
            / f"select-to-copy-autostart-{os.getpid()}.xml"
        )
        result: CommandResult | None = None
        try:
            temp_path.write_text(self._build_task_xml(), encoding="utf-16")
            result = self._runner(
                ["/Create", "/XML", str(temp_path), "/TN", self._task_name, "/F"]
            )
        except OSError as error:
            self._logger.warning(
                "Не удалось подготовить XML задачи автозагрузки: %s", error
            )
            return False
        finally:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass

        if result is None:
            return False
        self._log_command_failure(result, "создать")
        return result.returncode == 0

    def _delete_task(self) -> bool:
        result = self._runner(["/Delete", "/TN", self._task_name, "/F"])
        self._log_command_failure(result, "удалить")
        return result.returncode == 0

    def _build_task_xml(self) -> str:
        if self._executable_path is None:
            raise RuntimeError("Путь к исполняемому файлу не задан.")

        executable = _escape_xml(str(self._executable_path))
        working_directory = _escape_xml(str(self._executable_path.parent))
        user_id = _escape_xml(self._user_id)
        description = _escape_xml(
            f"Запускает {APP_NAME} с правами администратора при входе пользователя."
        )

        return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.3" xmlns="{TASK_NAMESPACE}">
  <RegistrationInfo>
    <Description>{description}</Description>
  </RegistrationInfo>
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <UserId>{user_id}</UserId>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>{user_id}</UserId>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <Duration>PT10M</Duration>
      <WaitTimeout>PT1H</WaitTimeout>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{executable}</Command>
      <WorkingDirectory>{working_directory}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""

    def _run_schtasks(self, args: list[str]) -> CommandResult:
        system_root = os.environ.get("SystemRoot", r"C:\Windows")
        schtasks = Path(system_root) / "System32" / "schtasks.exe"
        if not schtasks.is_file():
            schtasks = Path("schtasks.exe")

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            completed = subprocess.run(
                [str(schtasks), *args],
                capture_output=True,
                check=False,
                creationflags=creationflags,
                timeout=15,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            self._logger.warning("Не удалось запустить schtasks: %s", error)
            return CommandResult(
                returncode=1,
                stderr=str(error).encode("utf-8", errors="replace"),
            )
        return CommandResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

    def _log_command_failure(self, result: CommandResult, action: str) -> None:
        if result.returncode == 0:
            return
        details = _decode_output(result.stderr).strip()
        if not details:
            details = _decode_output(result.stdout).strip()
        if not details:
            details = f"код {result.returncode}"
        self._logger.warning(
            "Не удалось %s задачу автозагрузки: %s", action, details
        )

    @staticmethod
    def _resolve_user_id() -> str:
        try:
            import win32api
            import win32security

            token = win32security.OpenProcessToken(
                win32api.GetCurrentProcess(), win32security.TOKEN_QUERY
            )
            sid = win32security.GetTokenInformation(
                token, win32security.TokenUser
            )[0]
            return win32security.ConvertSidToStringSid(sid)
        except Exception:
            domain = os.environ.get("USERDOMAIN", "").strip()
            username = os.environ.get("USERNAME", "").strip()
            if domain and username:
                return f"{domain}\\{username}"
            return username
