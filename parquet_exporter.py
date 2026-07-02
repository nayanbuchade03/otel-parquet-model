import os
import time
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import boto3
from botocore.exceptions import NoCredentialsError
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

class ParquetS3SpanExporter(SpanExporter):
    def __init__(self, bucket_name, local_buffer_dir="./buffer", flush_threshold=10):
        self.bucket_name = bucket_name
        self.local_buffer_dir = local_buffer_dir
        self.flush_threshold = flush_threshold
        self.buffer = []
        
        self.s3_client = boto3.client('s3')
        
        if not os.path.exists(self.local_buffer_dir):
            os.makedirs(self.local_buffer_dir)

    def export(self, spans):
        for span in spans:
            span_data = {
                "trace_id": format(span.context.trace_id, '032x'),
                "span_id": format(span.context.span_id, '016x'),
                "name": span.name,
                "start_time": span.start_time,
                "end_time": span.end_time,
                "duration_ns": span.end_time - span.start_time,
                "status_code": span.status.status_code.name,
                "attributes": str(span.attributes)
            }
            self.buffer.append(span_data)

        if len(self.buffer) >= self.flush_threshold:
            self.flush_to_parquet()
            
        return SpanExportResult.SUCCESS

    def flush_to_parquet(self):
        if not self.buffer:
            return

        print(f"Memory buffer threshold reached ({len(self.buffer)} spans). Initiating Multi-Stage Flush:")
        
        df = pd.DataFrame(self.buffer)
        table = pa.Table.from_pandas(df)
        
        timestamp = int(time.time())
        filename = f"spans_{timestamp}.parquet"
        local_path = os.path.join(self.local_buffer_dir, filename)
        
        pq.write_table(table, local_path, compression='SNAPPY')
        print(f"Successfully wrote local compressed Parquet file: {local_path}")
        
        self.upload_to_s3(local_path, filename)
        self.buffer.clear()

    def upload_to_s3(self, local_path, filename):
        s3_key = f"telemetry/date={time.strftime('%Y-%m-%d')}/{filename}"
        try:
            print(f"Shipping {filename} to S3 data lake bucket: {self.bucket_name}")
            self.s3_client.upload_file(local_path, self.bucket_name, s3_key)
            print(f"Upload complete. S3 URI: s3://{self.bucket_name}/{s3_key}")
            
            os.remove(local_path)
        except NoCredentialsError:
            print("AWS Credentials not found. Local file retained in buffer.")
        except Exception as e:
            print(f"S3 Upload Failed: {str(e)}")

    def shutdown(self):
        self.flush_to_parquet()