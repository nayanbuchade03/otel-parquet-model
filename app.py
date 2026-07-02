import time
import random
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from parquet_exporter import ParquetS3SpanExporter

S3_BUCKET = "my-ctrlb-poc-bucket" 
exporter = ParquetS3SpanExporter(bucket_name=S3_BUCKET, flush_threshold=5)

provider = TracerProvider()
processor = SimpleSpanProcessor(exporter)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("payment-service")

def process_payment():
    with tracer.start_as_current_span("ValidateCard") as span:
        span.set_attribute("payment.type", "credit_card")
        time.sleep(random.uniform(0.1, 0.3))
        
    with tracer.start_as_current_span("BankAuthorization") as span:
        if random.random() < 0.1:
            span.set_attribute("error", True)
            span.set_attribute("error.message", "Timeout communicating with upstream gateway")
        time.sleep(random.uniform(0.2, 0.5))

if __name__ == "__main__":
    print("Starting instrumented application loop")
    try:
        for i in range(12):
            print(f"\nHandling Request #{i+1}")
            with tracer.start_as_current_span("UserCheckoutGateway") as root_span:
                root_span.set_attribute("http.method", "POST")
                process_payment()
            time.sleep(0.5)
    finally:
        processor.shutdown()