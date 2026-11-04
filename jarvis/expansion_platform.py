from __future__ import annotations

from .computer_interaction import ComputerInteractionService
from .camera_registry import CameraRegistry
from .browser_driver import BrowserDriverRegistry
from .browser_observation import BrowserObservationProvider
from .browser_service import BrowserService
from .device_registry import DeviceProviders, DeviceRegistry
from .device_service import DeviceService
from .device_capabilities import DeviceCapabilityProjector
from .device_control import GovernedDeviceControl
from .device_group_control import DeviceGroupControl
from .device_groups import DeviceGroupRegistry
from .device_observation import DeviceObservationProvider
from .device_provider_lifecycle import DeviceProviderLifecycleRegistry
from .device_receipts import DeviceReceiptStore
from .device_reconciliation import DeviceReconciler
from .device_state_cache import DeviceStateCache
from .endpoint_auth import EndpointAuthenticator
from .endpoint_transport import EndpointTransportHub
from .perception_registry import PerceptionRegistry
from .perception_registry import PerceptionProvider, PerceptionState
from .perception_pipeline import PerceptionPipeline
from .perception_privacy import PerceptionPrivacyPolicy
from .perception_service import AdvancedPerceptionService
from .perception_session import PerceptionSession, PerceptionSessionRegistry
from .expansion_models import ObservationKind
from .presentation_router import PresentationRouter
from .quest_endpoint import register_quest
from .smart_home import SmartHomeRegistry
from .smart_home_bridge import SmartHomeBridge
from .spatial_input import SpatialInputBuffer, SpatialIntentAdapter
from .spatial_scene import SpatialScene
from .state_sync import StateSynchronizer
from .screen_observation_provider import ScreenObservationProvider
from .screen_perception import ScreenPerceptionUnavailable
from .windows_computer_driver import WindowsComputerDriver
from .visual_context import VisualContextBridge


class ExpansionPlatform:
    """One-core expansion foundation.

    The platform owns endpoint presentation and inventory services. It exposes
    no capability executor and mints no policy authority. Consequential device
    and computer services fail closed until an external authorizer and qualified
    provider/driver are explicitly injected.
    """

    def __init__(
        self,
        endpoints,
        *,
        endpoint_authenticator=None,
        computer_driver=None,
        computer_authorizer=None,
        device_authorizer=None,
        screen_provider=None,
        browser_driver=None,
        browser_driver_id="browser-main",
        browser_authorizer=None,
        browser_policy=None,
        install_windows_support=True,
    ):
        self.endpoints = endpoints
        self.transport = EndpointTransportHub()
        self.endpoint_auth = endpoint_authenticator or EndpointAuthenticator()
        self.perception = PerceptionRegistry()
        self.cameras = CameraRegistry()
        self.perception_sessions = PerceptionSessionRegistry()
        self.perception_pipeline = PerceptionPipeline()
        self.perception_privacy = PerceptionPrivacyPolicy()
        self.advanced_perception = AdvancedPerceptionService(
            self.perception,
            self.perception_pipeline,
            self.perception_privacy,
            self.perception_sessions,
        )
        self.spatial_scene = SpatialScene()
        self.visual_context = VisualContextBridge()
        self.screen_provider = screen_provider
        self.screen_error = None
        if self.screen_provider is None and install_windows_support:
            try:
                self.screen_provider = ScreenObservationProvider()
            except (RuntimeError, ScreenPerceptionUnavailable) as error:
                self.screen_error = str(error)
        if self.screen_provider is not None:
            self.perception.register(
                PerceptionProvider(
                    id=self.screen_provider.ID,
                    kinds=(ObservationKind.SCREEN.value,),
                    observe=self.screen_provider.observe,
                    description="Read-only local Windows screen and visible-window metadata.",
                )
            )
        self.browser_drivers = BrowserDriverRegistry()
        self.browser_driver_id = browser_driver_id
        if browser_driver is not None:
            self.browser_drivers.register(browser_driver_id, browser_driver)
        self.browser = BrowserService(
            self.browser_drivers,
            driver_id=browser_driver_id,
            browser_policy=browser_policy,
            authorizer=browser_authorizer,
        )
        self.browser_observation = BrowserObservationProvider()
        self.perception.register(
            PerceptionProvider(
                id=self.browser_observation.ID,
                kinds=(ObservationKind.TEXT.value,),
                observe=self._observe_browser_page,
                state=(
                    PerceptionState.AVAILABLE
                    if browser_driver is not None
                    else PerceptionState.REQUIRES_SETUP
                ),
                description="Governed browser page text and link observations.",
            )
        )
        self.spatial = SpatialInputBuffer()
        self.spatial_intent = SpatialIntentAdapter()
        self.presentation = PresentationRouter(self.endpoints, self.transport)
        self.state = StateSynchronizer(self.transport)
        self.devices = DeviceRegistry()
        self.device_providers = DeviceProviders()
        self.device_service = DeviceService(
            self.devices,
            self.device_providers,
            authorizer=device_authorizer,
        )
        self.device_receipts = DeviceReceiptStore()
        self.device_control = GovernedDeviceControl(
            self.device_service,
            receipts=self.device_receipts,
        )
        self.device_reconciler = DeviceReconciler(self.device_service)
        self.device_cache = DeviceStateCache()
        self.device_observations = DeviceObservationProvider(self.device_service)
        self.perception.register(
            PerceptionProvider(
                id=self.device_observations.ID,
                kinds=(ObservationKind.DEVICE.value,),
                observe=self._observe_device,
                state=PerceptionState.REQUIRES_SETUP,
                description="Qualified read-only device state with provider provenance.",
            )
        )
        self.device_capabilities = DeviceCapabilityProjector()
        self.device_lifecycle = DeviceProviderLifecycleRegistry(self.devices)
        self.device_groups = DeviceGroupRegistry(self.devices)
        self.device_group_control = DeviceGroupControl(self.device_groups, self.device_control)
        self.smart_home = SmartHomeRegistry()
        self.smart_home_bridge = SmartHomeBridge(self.smart_home, self.device_lifecycle)
        if computer_driver is None and install_windows_support:
            try:
                computer_driver = WindowsComputerDriver()
            except RuntimeError:
                computer_driver = None
        self.computer = ComputerInteractionService(
            computer_driver,
            authorizer=computer_authorizer,
        )
        self.quest = register_quest(self.endpoints)

    def configure_preview_app_permission_authority(self, authority):
        """Explicit trusted-host preview only; never override existing security.

        This does not authenticate a Windows user or create production rights.
        Only opt in after local operator enrollment; launch/UIA also require
        explicit app enrollment, scoped grants and per-action permits.
        """
        from .app_permissions import ApplicationPermissionAuthority
        if not isinstance(authority, ApplicationPermissionAuthority):
            raise TypeError("ApplicationPermissionAuthority required")
        if self.computer.authorizer is not None:
            raise PermissionError("existing computer authorizer cannot be replaced")
        if self.computer.driver is None:
            raise RuntimeError("computer driver unavailable")
        status = authority.status()
        if not status["enrolled"] or status["stopped"]:
            raise PermissionError("active trusted operator enrollment required")
        self.computer.authorizer = authority.authorize
        return self.computer

    def configure_approved_app_launch(self, catalog, *, foreground_identity=None):
        """Trusted-host opt-in only; no model-facing setup or new authority.

        The existing independent computer authorizer stays mandatory.
        Enrolled executable identity must match foreground process identity
        immediately before keyboard or pointer input is submitted.
        """
        from .app_launch import ApprovedAppCatalog, ApprovedWindowsAppDriver
        from .foreground_app_guard import ForegroundAppGuard
        from .uia_app_driver import UIAutomationDispatchDriver
        if not isinstance(catalog, ApprovedAppCatalog):
            raise TypeError("ApprovedAppCatalog required")
        if self.computer.authorizer is None or self.computer.driver is None:
            raise PermissionError("qualified driver and external authorizer required")
        if isinstance(
            self.computer.driver, (ApprovedWindowsAppDriver, UIAutomationDispatchDriver)
        ):
            raise RuntimeError("app launch already configured")
        guarded = ForegroundAppGuard(
            self.computer.driver, catalog, identity=foreground_identity
        )
        self.computer.driver = ApprovedWindowsAppDriver(guarded, catalog)
        return self.computer

    def configure_approved_app_uia(self, catalog, *, foreground_identity=None,
                                   uia_backend=None):
        """Trusted-host opt-in to semantic UI controls; authorization stays external.

        Requires launch/input guard configuration to be complete first.
        Does not enroll apps, grant rights, expose a model tool, or start a process.
        """
        from .app_launch import ApprovedAppCatalog, ApprovedWindowsAppDriver
        from .uia_app_driver import GovernedUIAutomationDriver, UIAutomationDispatchDriver
        if not isinstance(catalog, ApprovedAppCatalog):
            raise TypeError("ApprovedAppCatalog required")
        if self.computer.authorizer is None:
            raise PermissionError("external computer authorizer required")
        current = self.computer.driver
        if not isinstance(current, ApprovedWindowsAppDriver):
            raise RuntimeError("configure_approved_app_launch must run first")
        if current.catalog is not catalog:
            raise PermissionError("catalog identity must match launch guard")
        uia = GovernedUIAutomationDriver(
            catalog, identity=foreground_identity, backend=uia_backend
        )
        self.computer.driver = UIAutomationDispatchDriver(current, uia)
        return self.computer

    def configure_perception_stop(self, stop_requested):
        self.advanced_perception.stop_requested = stop_requested
        return self.advanced_perception

    def start_perception_session(self, endpoint_id, source_ids, *, explicit=False):
        if self.endpoints.get(endpoint_id) is None:
            raise KeyError(endpoint_id)
        source_ids = tuple(source_ids)
        for provider_id in source_ids:
            provider = self.perception.get(provider_id)
            if provider is None or provider.state not in {
                PerceptionState.AVAILABLE,
                PerceptionState.DEGRADED,
            }:
                raise RuntimeError(f"provider unavailable: {provider_id}")
        return self.perception_sessions.start(
            PerceptionSession(endpoint_id, source_ids, explicit=explicit)
        )

    def stop_perception_session(self, session_id):
        return self.perception_sessions.stop(session_id)

    def observe_advanced(
        self, session_id, provider_id, *, source_kind="camera", private_mode=False, **kwargs
    ):
        session = self.perception_sessions.get(session_id)
        if session is None:
            raise KeyError(session_id)
        return self.advanced_perception.observe(
            session,
            provider_id,
            source_kind=source_kind,
            private_mode=private_mode,
            **kwargs,
        )

    def configure_device_control(self, authorizer, *, stop_requested=None):
        """Bind existing JARVIS policy to device dispatch after construction."""
        self.device_service.authorizer = authorizer.service_authorizer
        self.device_control = GovernedDeviceControl(
            self.device_service,
            authorizer=authorizer.authorize,
            receipts=self.device_receipts,
            stop_requested=stop_requested,
            discard_authorization=authorizer.discard,
        )
        self.device_group_control = DeviceGroupControl(
            self.device_groups,
            self.device_control,
            stop_requested=stop_requested,
        )
        self.device_authority = authorizer
        return self.device_control

    def project_device(self, device_id, capability_registry, *, local_provider=False):
        device = self.devices.require(device_id)
        projected = self.device_capabilities.project(device)
        for item in projected:
            if capability_registry.get(item.capability_id) is None:
                capability_registry.register(
                    self.device_capabilities.capability(item, local_provider=local_provider)
                )
        self.perception.get(self.device_observations.ID).state = PerceptionState.AVAILABLE
        return projected

    def _observe_device(self, *, endpoint_id, device_id, capability="state", session_id=None, project_id=None):
        observed = self.device_observations.observe(device_id, capability)
        return (
            self.device_observations.observation(
                endpoint_id,
                device_id,
                {
                    "capability": capability,
                    "value": observed.public()["value"],
                    "provenance": observed.public()["provenance"],
                },
                session_id,
                project_id,
            ),
        )

    def observe_device(self, device_id, capability="state", *, endpoint_id="desktop-main", session_id=None, project_id=None):
        return self.perception.observe(
            self.device_observations.ID,
            endpoint_id=endpoint_id,
            device_id=device_id,
            capability=capability,
            session_id=session_id,
            project_id=project_id,
        )

    def register_endpoint_credential(self, endpoint_id, credential, *, trusted_operator=False):
        endpoint = self.endpoints.get(endpoint_id)
        if endpoint is None:
            raise KeyError(endpoint_id)
        registration = self.endpoint_auth.register(
            endpoint_id,
            credential,
            trusted_operator=trusted_operator,
        )
        endpoint.trusted_operator = bool(trusted_operator)
        return registration

    def attach_endpoint(self, endpoint_id, credential, send, *, ttl=None):
        endpoint = self.endpoints.get(endpoint_id)
        if endpoint is None:
            raise KeyError(endpoint_id)
        token, session = self.endpoint_auth.authenticate(endpoint_id, credential, ttl=ttl)
        self.transport.attach(endpoint_id, send)
        self.endpoints.touch(endpoint_id, "ONLINE")
        endpoint.trusted_operator = session.trusted_operator
        return token, session

    def detach_endpoint(self, endpoint_id, token):
        self.endpoint_auth.validate(endpoint_id, token)
        self.transport.detach(endpoint_id)
        self.endpoint_auth.revoke(token)
        self.endpoints.touch(endpoint_id, "DISCONNECTED")

    def endpoint_ready(self, endpoint_id):
        endpoint = self.endpoints.get(endpoint_id)
        if endpoint is None:
            return False
        if endpoint.type in {"desktop", "voice"}:
            return endpoint.connected
        return self.transport.connected(endpoint_id) and self.endpoint_auth.active(endpoint_id)

    def ingest_spatial(self, event):
        self.spatial.ingest(event)
        return self.spatial_intent.hint(event)

    def observe_screen(self, endpoint_id="desktop-main"):
        """Return metadata-only screen observations.

        Raw pixels require an explicit internal provider call and are never
        exposed through this generic platform method.
        """
        if self.screen_provider is None:
            raise RuntimeError(self.screen_error or "screen perception unavailable")
        return self.perception.observe(
            self.screen_provider.ID,
            endpoint_id=endpoint_id,
            include_pixels=False,
        )

    def _observe_browser_page(self, *, endpoint_id, page, session_id=None, project_id=None):
        return (
            self.browser_observation.observation(
                endpoint_id=endpoint_id,
                page=page,
                session_id=session_id,
                project_id=project_id,
            ),
        )

    def observe_browser_page(
        self,
        page,
        *,
        endpoint_id="desktop-main",
        session_id=None,
        project_id=None,
    ):
        return self.perception.observe(
            self.browser_observation.ID,
            endpoint_id=endpoint_id,
            page=page,
            session_id=session_id,
            project_id=project_id,
        )

    def public(self):
        return {
            "transport": self.transport.inventory(),
            "authentication": self.endpoint_auth.public(),
            "perception": self.perception.public(),
            "advanced_perception": {
                "cameras": self.cameras.public(),
                "sessions": self.perception_sessions.public(),
                "ambient_capture": False,
                "raw_pixels_retained_by_default": False,
                "personal_memory_admission": False,
            },
            "devices": self.devices.public(),
            "device_providers": self.device_providers.public(),
            "device_provider_lifecycle": self.device_lifecycle.public(),
            "device_groups": self.device_groups.public(),
            "device_receipts": self.device_receipts.public(),
            "device_effects_available": bool(
                self.device_providers.public()
                and self.device_service.authorizer is not None
            ),
            "smart_home": self.smart_home.public(),
            "computer_available": self.computer.available,
            "computer_driver_available": self.computer.driver_available,
            "screen_perception_available": self.screen_provider is not None,
            "browser": {
                "drivers": self.browser_drivers.public(),
                "driver_available": self.browser_drivers.get(self.browser_driver_id)
                is not None,
                "effects_available": self.browser_drivers.get(self.browser_driver_id)
                is not None
                and self.browser.authorizer is not None,
            },
            "state": self.state.snapshot(),
        }
