import os
import logging

from opentelemetry.sdk.resources import Resource
from azure.monitor.opentelemetry import configure_azure_monitor

from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)

from app.settings import settings

logger = logging.getLogger(__name__)

def configure_otel(service_name: str) -> None:
    """
    Configura OpenTelemetry según el backend de observabilidad.
    """

    OBSERVABILITY_BACKEND = settings.OBSERVABILITY_BACKEND

    resource = Resource.create(
        {
            "service.name": service_name,
        }
    )

    if OBSERVABILITY_BACKEND == "azure":
        logger.info("Configuring OpenTelemetry with Azure Monitor")

        configure_azure_monitor(resource=resource)

    elif OBSERVABILITY_BACKEND == "stdout":
        logger.info("Configuring OpenTelemetry with stdout exporters")

        tracer_provider = TracerProvider(resource=resource)
        tracer_provider.add_span_processor(
            SimpleSpanProcessor(ConsoleSpanExporter())
        )
        trace.set_tracer_provider(tracer_provider)

        metric_reader = PeriodicExportingMetricReader(
            ConsoleMetricExporter()
        )
        meter_provider = MeterProvider(
            resource=resource,
            metric_readers=[metric_reader],
        )
        metrics.set_meter_provider(meter_provider)

    else:
        raise ValueError(f"Backend de observabilidad desconocido: {OBSERVABILITY_BACKEND}")
