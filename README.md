# OTel Parquet Model

A high-performance, stateless OpenTelemetry (OTel) span processor and ingestion pipeline. This project intercepts high-cardinality telemetry data, buffers it in memory, converts it into highly compressed columnar data (Apache Parquet), and flushes it directly to object storage (S3).

By bypassing traditional "hot storage" databases (like Elasticsearch or native ClickHouse configurations), this pipeline demonstrates a foundational architecture for decoupled compute and storage in modern observability.

## Tech Stack

**Runtime:** Python

**Telemetry Standard:** OpenTelemetry API & SDK

**Data Processing:** Pandas, PyArrow

**Storage Format:** Apache Parquet

**Cloud Storage:** Amazon S3 (boto3)

## Core Features

**Zero-Dependency High Performance:** Bypasses heavy intermediate collectors (like Logstash) by acting as a direct Span Processor.

**MemTable Buffering:** Uses an in-memory buffer to absorb high-speed telemetry writes, ensuring zero disk I/O blocking on the main application thread.

**Columnar Compression:** Achieves ~85-90% data compression relative to raw JSON by grouping identical data types (Trace IDs, Timestamps) in columns before applying SNAPPY compression.

**Decoupled Cloud Sync:** Asynchronously ships immutable Parquet files to S3, making the data instantly available for stateless query workers.

**Automated Cache Eviction:** Gracefully handles local disk cleanup once files are successfully synced to object storage.

### Design Philosophy & Architecture

- Traditional observability platforms choke on the high cardinality of OpenTelemetry TraceIDs and SpanIDs, forcing engineering teams to pay massive infrastructure taxes for indexing and hot storage.

- This project simulates the ingestion layer of a next-generation observability engine.

### The Multi-Stage Flush Pipeline

- The MemTable (RAM): OTel spans are intercepted by a custom SpanExporter and held in an in-memory buffer.

- Columnar Transformation: Once the batch threshold is met, the raw row-based JSON data is aggressively transformed into a strictly typed, columnar format.

- Local Flush (Disk): The data is compressed and flushed to local disk as an immutable .parquet file.

- Decoupled Storage (S3): The immutable file is shipped to Amazon S3, ready for stateless query workers.


## Quick Start

1. Clone the repository and install dependencies

    - git clone https://github.com/nayanbuchade03/otel-parquet-model.git

    - cd otel-parquet-lake

    - pip install opentelemetry-api opentelemetry-sdk pandas pyarrow boto3


2. Configuration

    - By default, the pipeline will attempt to push to S3. If AWS credentials are not found in your environment, it will gracefully fallback to local retention in the ./buffer directory.

    - Open app.py and modify S3_BUCKET = "your-s3-bucket" if you wish to test cloud syncing.

3. Run the Application Simulator
Start the simulated payment service to generate high-cardinality OTel traces:

    - python app.py


    - Watch the terminal as the processor hits the memory threshold and triggers the multi-stage flush to Parquet.

4. Verify the Columnar Output

    - Use the included inspection script to read the compressed Parquet file directly from disk and view the structured DataFrame:

    - python read_parquet.py


## Repository Structure

.\
├── app.py                  
├── parquet_exporter.py     
├── read_parquet.py        
├── buffer/                
└── README.md              