# Local HTTP latency

One warm-up excluded per endpoint. Sequential calls include loopback HTTP, JSON and client schema validation. Chat uses rules. Feedback repeats the same like to check idempotency. No browser rendering or external inference is included.

|Endpoint|Runs|Mean ms|Median ms|P95 ms|
|---|---:|---:|---:|---:|
|health|20|2.386|2.208|3.05|
|search|20|5.285|5.312|5.952|
|recommend|20|15.839|8.867|18.822|
|chat|20|13.974|12.398|30.365|
|feedback|20|9.753|9.882|10.687|
|reset|20|3.435|3.268|4.611|

Windows-10-10.0.26300-SP0, AMD64 Family 23 Model 160 Stepping 0, AuthenticAMD, 8 logical CPUs, 7.31 GiB, Python 3.11.15. Warm-cache process launch to ready 9.329 s including polling. Independent bundle load 1.144 s. Worker tree RSS after first list 293.4 MiB. Restart and UI readiness passed. Equal-weight endpoint mean 8.445 ms.