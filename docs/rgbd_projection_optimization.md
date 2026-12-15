# RGB-D projection optimization

The prior two np.isin membership passes and repeated depth validity calculations are replaced with fixed uint8 lookup tables and one shared depth validity mask. The point subsampling, class membership (including unknown), geometry, source stamps and safety settings are unchanged. The ROS node logs cumulative average wall processing time every 100 successful projections.

Local synthetic evidence, NumPy 2.3.5, 200 interleaved repetitions after 20 warmups per implementation:
- 128 x 192: original median 0.3471 ms, optimized 0.1480 ms (~2.35x).
- 480 x 640: original median 4.5911 ms, optimized 1.9208 ms (~2.39x).
- Five pure Python regression tests passed (0.07 s), including byte-identical XYZ output on test cases.

Reproduction: python -m pytest -q tests/test_projection_core.py; python -m scripts.benchmark_projection

The benchmark measures mask selection only, not inference, transport, total projection, end-to-end ROS latency, or navigation success. Synthetic input timing does not demonstrate accuracy improvement. Full runtime validation remains pending. Semantic grid freshness remains 0.5 simulation seconds.
