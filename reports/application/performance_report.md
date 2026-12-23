# Local HTTP latency

One warm-up excluded per endpoint. Sequential calls include loopback HTTP, JSON and client schema validation. Chat uses rules. Feedback repeats the same like to check idempotency. No browser rendering or external inference is included.

|Endpoint|Runs|Mean ms|Median ms|P95 ms|
|---|---:|---:|---:|---:|
|health|20|2.483|2.428|3.209|
|search|20|4.89|4.69|5.775|
|recommend|20|8.382|8.359|9.375|
|chat|20|10.218|10.151|11.382|
|feedback|20|10.094|9.986|11.291|
|reset|20|3.671|3.393|4.934|