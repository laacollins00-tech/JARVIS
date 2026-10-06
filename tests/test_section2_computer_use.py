import ctypes
import hashlib
import inspect
from types import SimpleNamespace
import unittest

from jarvis.capability_adapters import CapabilityAdapters
from jarvis.capability_registry import default_registry
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_models import ObservationKind
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.orchestration_models import RequestEnvelope, RouteKind, RouteDecision
from jarvis.orchestrator import Orchestrator
from jarvis.planner import Planner
from jarvis.screen_observation_provider import ScreenObservationProvider
from jarvis.screen_perception import ScreenFrame, WindowInfo, WindowsScreenPerception
from jarvis.windows_computer_driver import ComputerInputUncertain, WindowsComputerDriver


class FakePerception:
    def __init__(self):
        self.capture_calls = 0
        self.window = WindowInfo(7, "Fixture", 10, 20, 210, 120, True)

    def screen_size(self):
        return 800, 600

    def foreground_window(self):
        return self.window

    def windows(self):
        return (self.window,)

    def capture(self):
        self.capture_calls += 1
        return ScreenFrame(2, 1, 1.0, "a" * 64, b"BMfixture")


class FakeUser32:
    def __init__(self, sent=None):
        self.sent = sent
        self.calls = []

    def GetSystemMetrics(self, index):
        return 100 if index == 0 else 80

    def SendInput(self, count, array, size):
        self.calls.append((count, size))
        return count if self.sent is None else self.sent


class FakeCaptureUser32:
    def GetSystemMetrics(self, index):
        return 2 if index == 0 else 1

    def GetDC(self, hwnd):
        return 10

    def ReleaseDC(self, hwnd, dc):
        return 1


class FakeGDI32:
    def __init__(self):
        self.deleted = []
        self.select_calls = 0

    def CreateCompatibleDC(self, dc):
        return 11

    def CreateCompatibleBitmap(self, dc, width, height):
        return 12

    def SelectObject(self, dc, value):
        self.select_calls += 1
        return 13

    def BitBlt(self, *args):
        return 1

    def GetDIBits(self, dc, bitmap, start, height, pixels, header, colors):
        ctypes.memset(pixels, 0xAB, 8)
        return height

    def DeleteObject(self, value):
        self.deleted.append(("object", value))
        return 1

    def DeleteDC(self, value):
        self.deleted.append(("dc", value))
        return 1


class Section2ComputerUseTests(unittest.TestCase):
    def test_bmp_capture_is_bounded_hashed_and_releases_gdi_objects(self):
        gdi = FakeGDI32()
        frame = WindowsScreenPerception(user32=FakeCaptureUser32(), gdi32=gdi).capture()
        self.assertEqual((frame.width, frame.height), (2, 1))
        self.assertTrue(frame.bmp.startswith(b"BM"))
        self.assertEqual(len(frame.bmp), 62)
        self.assertEqual(frame.sha256, hashlib.sha256(frame.bmp).hexdigest())
        self.assertEqual(gdi.select_calls, 2)
        self.assertEqual(gdi.deleted, [("object", 12), ("dc", 11)])

    def test_metadata_observation_is_default_and_pixels_are_opt_in(self):
        perception = FakePerception()
        provider = ScreenObservationProvider(perception)
        observation = provider.observe("desktop-main")[0]
        self.assertEqual(observation.kind, ObservationKind.SCREEN)
        self.assertEqual(observation.payload["screen"], {"width": 800, "height": 600})
        self.assertEqual(observation.payload["foreground_window"]["title"], "Fixture")
        self.assertNotIn("_frame_bytes", observation.payload)
        self.assertEqual(perception.capture_calls, 0)

        with_pixels = provider.observe("desktop-main", include_pixels=True)[0]
        self.assertEqual(with_pixels.payload["_frame_bytes"], b"BMfixture")
        public = provider.public(with_pixels)
        self.assertNotIn("_frame_bytes", public["payload"])
        self.assertEqual(public["payload"]["frame"]["format"], "bmp")

    def test_platform_registers_screen_provider_without_enabling_effects(self):
        driver = WindowsComputerDriver(user32=FakeUser32())
        platform = ExpansionPlatform(
            default_endpoints(),
            screen_provider=ScreenObservationProvider(FakePerception()),
            computer_driver=driver,
            install_windows_support=False,
        )
        self.assertTrue(platform.public()["screen_perception_available"])
        self.assertTrue(platform.public()["computer_driver_available"])
        self.assertFalse(platform.public()["computer_available"])
        self.assertEqual(platform.perception.public()[0]["id"], "windows.screen")
        with self.assertRaises(PermissionError):
            platform.computer.execute(
                ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"),
                authorization=True,
            )
        self.assertEqual(driver.user32.calls, [])

    def test_read_only_screen_capability_uses_metadata_adapter(self):
        platform = ExpansionPlatform(
            default_endpoints(),
            screen_provider=ScreenObservationProvider(FakePerception()),
            install_windows_support=False,
        )
        app = SimpleNamespace(unified=SimpleNamespace(expansion=platform))
        capability = default_registry().require("screen.observe")
        result = CapabilityAdapters(app).execute(capability, {"endpoint_id": "desktop-main"})
        self.assertTrue(result.verified)
        self.assertNotIn("_frame_bytes", repr(result.value))
        request = RequestEnvelope("show screen")
        plan = Planner(default_registry()).deterministic(
            request,
            RouteDecision(RouteKind.LOOKUP, 1.0, "fixture"),
        )
        self.assertEqual(plan.steps[0].capability_id, "screen.observe")

        orchestrated = Orchestrator(app).handle(RequestEnvelope("show screen"))["run"]
        self.assertEqual(orchestrated.state.value, "COMPLETED")
        self.assertEqual(orchestrated.results[0]["observations"][0]["kind"], "screen")

    def test_pointer_and_keyboard_driver_results_remain_unobserved(self):
        user32 = FakeUser32()
        driver = WindowsComputerDriver(user32=user32)
        click = driver.execute(ComputerAction(ComputerActionKind.POINTER_CLICK, x=50, y=40))
        self.assertEqual((click["state"], click["events_submitted"], click["observed"]), ("requested", 3, False))
        typed = driver.execute(ComputerAction(ComputerActionKind.TYPE_TEXT, text="A🙂"))
        self.assertEqual(typed["events_submitted"], 6)
        key = driver.execute(ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"))
        self.assertEqual(key["events_submitted"], 2)
        self.assertEqual([call[0] for call in user32.calls], [3, 6, 2])

    def test_driver_bounds_actions_and_reports_partial_input_as_uncertain(self):
        driver = WindowsComputerDriver(user32=FakeUser32())
        for action in (
            ComputerAction(ComputerActionKind.POINTER_MOVE, x=-1, y=0),
            ComputerAction(ComputerActionKind.TYPE_TEXT, text=""),
            ComputerAction(ComputerActionKind.KEY_PRESS, key="control"),
            ComputerAction(ComputerActionKind.OPEN_APPROVED_APP, target="notepad"),
        ):
            with self.assertRaises(ValueError):
                driver.execute(action)
        with self.assertRaises(ComputerInputUncertain):
            WindowsComputerDriver(user32=FakeUser32(sent=1)).execute(
                ComputerAction(ComputerActionKind.POINTER_CLICK, x=10, y=10)
            )

    def test_effect_service_requires_external_authorizer_even_with_driver(self):
        user32 = FakeUser32()
        driver = WindowsComputerDriver(user32=user32)
        action = ComputerAction(ComputerActionKind.KEY_PRESS, key="escape")
        service = ComputerInteractionService(driver)
        with self.assertRaises(PermissionError):
            service.execute(action, authorization=True)
        self.assertEqual(user32.calls, [])
        permit = object()
        service = ComputerInteractionService(
            driver,
            authorizer=lambda candidate, authorization: candidate is action and authorization is permit,
        )
        result = service.execute(action, authorization=permit)
        self.assertEqual((result["state"], result["observed"]), ("requested", False))

    def test_driver_has_no_shell_or_process_surface(self):
        source = inspect.getsource(WindowsComputerDriver)
        for forbidden in ("subprocess", "powershell", "cmd.exe", "shell=True", "os.system"):
            self.assertNotIn(forbidden, source.lower())
        capability = default_registry().get("computer.interact")
        self.assertEqual(capability.availability.value, "REQUIRES_SETUP")
        self.assertEqual(capability.confirmation.value, "REQUIRED")


if __name__ == "__main__":
    unittest.main()
