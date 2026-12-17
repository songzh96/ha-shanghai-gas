"""Sensors for the Shanghai Gas integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType

from .api import GasBill, GasData
from .const import DATA_COORDINATOR, DOMAIN
from .coordinator import ShGasDataUpdateCoordinator
from .entity import ShGasEntity

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class ShGasSensorEntityDescription(SensorEntityDescription):
    """Describe a Shanghai Gas sensor."""

    value_fn: Callable[[GasData], StateType | date | None]
    attributes_fn: Callable[[GasData], dict[str, Any]] | None = None


def _bill_dict(bill: GasBill) -> dict[str, Any]:
    return {
        "period": bill.period,
        "billing_type": bill.billing_type,
        "amount": bill.amount,
        "overdue_fine": bill.overdue_fine,
        "consumption": bill.consumption,
        "year_consumption": bill.year_consumption,
        "price": bill.price,
        "last_reading": bill.last_reading,
        "current_reading": bill.current_reading,
        "billing_date": bill.billing_date.isoformat() if bill.billing_date else None,
        "read_date": bill.read_date.isoformat() if bill.read_date else None,
        "next_read_date": (
            bill.next_read_date.isoformat() if bill.next_read_date else None
        ),
        "last_payday": bill.last_payday.isoformat() if bill.last_payday else None,
        "payment_status": bill.payment_status,
    }


def _history_attributes(data: GasData) -> list[dict[str, Any]]:
    return [_bill_dict(bill) for bill in data.bills]


def _insurance_attributes(data: GasData) -> dict[str, Any]:
    latest_ins = data.latest_insurance
    return {
        "period": latest_ins.period if latest_ins else None,
        "billing_type": latest_ins.billing_type if latest_ins else None,
        "payment_status": latest_ins.payment_status if latest_ins else None,
        "billing_date": (
            latest_ins.billing_date.isoformat()
            if latest_ins and latest_ins.billing_date
            else None
        ),
        "last_payday": (
            latest_ins.last_payday.isoformat()
            if latest_ins and latest_ins.last_payday
            else None
        ),
        "unpaid_amount": data.unpaid_insurance_amount,
        "insurance_bills": [_bill_dict(bill) for bill in data.insurance_bills],
    }


SENSOR_DESCRIPTIONS: tuple[ShGasSensorEntityDescription, ...] = (
    ShGasSensorEntityDescription(
        key="latest_consumption",
        translation_key="latest_consumption",
        icon="mdi:fire",
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        device_class=SensorDeviceClass.GAS,
        state_class=SensorStateClass.TOTAL,
        value_fn=lambda data: data.latest.consumption if data.latest else None,
    ),
    ShGasSensorEntityDescription(
        key="year_consumption",
        translation_key="year_consumption",
        icon="mdi:fire-circle",
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        device_class=SensorDeviceClass.GAS,
        state_class=SensorStateClass.TOTAL,
        value_fn=lambda data: (
            data.year_use_count
            if data.year_use_count is not None
            else data.latest.year_consumption
            if data.latest
            else None
        ),
        attributes_fn=lambda data: {
            "first_limit": data.first_limit,
            "second_limit": data.second_limit,
            "first_price": data.first_price,
            "second_price": data.second_price,
            "third_price": data.third_price,
        },
    ),
    ShGasSensorEntityDescription(
        key="current_reading",
        translation_key="current_reading",
        icon="mdi:meter-gas",
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        device_class=SensorDeviceClass.GAS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda data: data.latest.current_reading if data.latest else None,
    ),
    ShGasSensorEntityDescription(
        key="latest_amount",
        translation_key="latest_amount",
        icon="mdi:currency-cny",
        native_unit_of_measurement="CNY",
        device_class=SensorDeviceClass.MONETARY,
        state_class=SensorStateClass.TOTAL,
        value_fn=lambda data: data.latest.amount if data.latest else None,
        attributes_fn=lambda data: {
            "history": _history_attributes(data),
            "month_consumption": data.month_consumption,
        },
    ),
    ShGasSensorEntityDescription(
        key="balance",
        translation_key="balance",
        icon="mdi:wallet-outline",
        native_unit_of_measurement="CNY",
        device_class=SensorDeviceClass.MONETARY,
        value_fn=lambda data: data.balance,
    ),
    ShGasSensorEntityDescription(
        key="pending_amount",
        translation_key="pending_amount",
        icon="mdi:cash-clock",
        native_unit_of_measurement="CNY",
        device_class=SensorDeviceClass.MONETARY,
        value_fn=lambda data: data.pending_amount,
    ),
    ShGasSensorEntityDescription(
        key="insurance_bill_amount",
        translation_key="insurance_bill_amount",
        icon="mdi:shield-check",
        native_unit_of_measurement="CNY",
        device_class=SensorDeviceClass.MONETARY,
        value_fn=lambda data: (
            data.latest_insurance.amount if data.latest_insurance else 0.0
        ),
        attributes_fn=_insurance_attributes,
    ),
    ShGasSensorEntityDescription(
        key="insurance_payment_status",
        translation_key="insurance_payment_status",
        icon="mdi:shield-alert-outline",
        value_fn=lambda data: (
            data.latest_insurance.payment_status
            if data.latest_insurance and data.latest_insurance.payment_status
            else "无"
        ),
        attributes_fn=lambda data: {
            "amount": data.latest_insurance.amount if data.latest_insurance else 0.0,
            "period": data.latest_insurance.period if data.latest_insurance else None,
            "last_payday": (
                data.latest_insurance.last_payday.isoformat()
                if data.latest_insurance and data.latest_insurance.last_payday
                else None
            ),
            "unpaid_amount": data.unpaid_insurance_amount,
        },
    ),
    ShGasSensorEntityDescription(
        key="latest_period",
        translation_key="latest_period",
        icon="mdi:calendar-month",
        device_class=SensorDeviceClass.DATE,
        value_fn=lambda data: data.latest.period_date if data.latest else None,
    ),
    ShGasSensorEntityDescription(
        key="next_read_date",
        translation_key="next_read_date",
        icon="mdi:calendar-clock",
        device_class=SensorDeviceClass.DATE,
        value_fn=lambda data: (
            data.next_read_date
            if data.next_read_date is not None
            else data.latest.next_read_date
            if data.latest
            else None
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Shanghai Gas sensors from a config entry."""
    coordinator: ShGasDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id][
        DATA_COORDINATOR
    ]
    entities = [
        ShGasSensor(coordinator, description) for description in SENSOR_DESCRIPTIONS
    ]
    _LOGGER.debug("Adding %s Shanghai Gas sensors", len(entities))
    async_add_entities(entities)


class ShGasSensor(ShGasEntity, SensorEntity):
    """Shanghai Gas sensor."""

    entity_description: ShGasSensorEntityDescription

    def __init__(
        self,
        coordinator: ShGasDataUpdateCoordinator,
        description: ShGasSensorEntityDescription,
    ) -> None:
        """Initialize a Shanghai Gas sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{self._customer_id}_{description.key}"
        self._attr_entity_registry_enabled_default = True
        suffix = (
            self._customer_id[-4:]
            if len(self._customer_id) >= 4
            else self._customer_id
        )
        self._attr_suggested_object_id = f"shanghai_gas_{suffix}_{description.key}"

    @property
    def native_value(self) -> StateType | date | None:
        """Return the native sensor value."""
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return sanitized extra state attributes."""
        if (
            self.coordinator.data is None
            or self.entity_description.attributes_fn is None
        ):
            return None
        attrs = dict(self.entity_description.attributes_fn(self.coordinator.data))
        if (
            self.entity_description.key
            not in {"insurance_bill_amount", "insurance_payment_status"}
            and self.coordinator.data.latest is not None
        ):
            attrs["period"] = self.coordinator.data.latest.period
            attrs["payment_status"] = self.coordinator.data.latest.payment_status
        attrs["bill_count"] = len(self.coordinator.data.bills)
        return attrs
