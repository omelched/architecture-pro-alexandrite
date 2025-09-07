from fastapi import FastAPI
from httpx import AsyncClient
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

app = FastAPI()


trace.set_tracer_provider(
    TracerProvider(resource=Resource.create({SERVICE_NAME: "service-a"}))
)
jaeger_exporter = JaegerExporter(  # jaeger
    agent_host_name="http://simplest-collector.observability",
    agent_port=4318,
)
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(jaeger_exporter)  # span creator
)


@app.get("/")
async def test_jaeger():
    async with AsyncClient("http://service-b:8000") as client:
        resp = await client.get()

    return {"message": "hello world"}


FastAPIInstrumentor.instrument_app(app)
