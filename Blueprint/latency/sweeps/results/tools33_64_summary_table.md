| tool | own: fault runs found (by env) | own healthy/normal fired | false alarms (other problems) | no verdict |
|---|---|---|---|---|
| 33_cpu_starved | sockshop 8/8 | 0 | 6: code_ctxswitch_storm 3, svc_cpu_cap 3 | 0 |
| 34_scan_fanout | controlled 15/15, sockshop 5/5 | 0 | 0: none | 0 |
| 35_thread_growth | controlled 12/12, sockshop 5/5 | 0 | 12: svc_mem_cap 8, svc_cpu_cap 2, cpu_weight 1, svc_net 1 | 0 |
| 36_cpu_runs | controlled 0/15, sockshop 10/10 | 0 | 113: rt_hog 20, anomaly_mem 16, noisy_neighbor 16, svc_mem_cap 15, anomaly_cpu 10, priority_inversion 10, resource_abuse 10, code_event_loop_block 5, code_serial_awaits 5, crash_loop 3, slow_query 2, svc_net 1 | 0 |
| 37_bytes_per_call | sockshop 5/5 | 0 | 0: none | 0 |
| 39_rt_cpu | controlled 15/15, sockshop 5/5 | 0 | 9: priority_inversion 9 | 0 |
| 40_big_resends | sockshop 0/5 | 0 | 7: svc_net 4, anomaly_net 3 | 0 |
| 41_log_errors | sockshop 0/5 | 0 | 50: code_event_loop_block 5, disk_full 5, dns_delay 5, fd_exhaustion 5, slow_client 5, slow_db 5, dns_delay_jvm 4, anomaly_net 3, conn_pool_exhaustion 3, error_storm 3, svc_cpu_cap 3, svc_mem_cap 3, port_exhaustion 1 | 0 |
| 42_new_programs | sockshop 5/5 | 0 | 105: svc_mem_cap 16, noisy_neighbor 8, anomaly_mem 7, fd_exhaustion 7, anomaly_cpu 5, anomaly_disk 5, conn_pool_exhaustion 5, data_exfiltration 5, deadlock 5, disk_full 5, lock_contention 5, nagle_delayed_ack 5, priority_inversion 5, resource_abuse 5, slow_db 5, fork_storm 4, svc_net 3, dns_delay 2, error_storm 2, anomaly_net 1 | 0 |
| 43_switch_rate | sockshop 5/5 | 0 | 5: slow_client 5 | 0 |
| 44_zero_window | controlled 15/15, sockshop 5/5 | 0 | 0: none | 0 |
| 45_conn_rate | controlled 15/15, sockshop 5/5 | 0 | 11: svc_mem_cap 8, retry_storm 3 | 0 |
| 46_pkt_order | sockshop 5/5 | 0 | 16: anomaly_net 11, svc_net 5 | 0 |
| 47_fd_growth | controlled 15/15, sockshop 5/5 | 0 | 27: anomaly_net 5, code_event_loop_block 5, code_serial_awaits 5, slow_client 5, dns_delay 4, svc_cpu_cap 3 | 0 |
| 48_unreaped | controlled 9/9, sockshop 5/5 | 0 | 0: none | 0 |
| 49_busy_sleep | sockshop 5/5 | 0 | 1: anomaly_mem 1 | 0 |
| 50_call_fanout | sockshop 5/5 | 0 | 160: svc_cpu_cap 15, retry_storm 15, rt_hog 15, listen_overflow 13, anomaly_mem 8, noisy_neighbor 8, slow_db 8, code_n_plus_one 6, anomaly_disk 5, code_unbounded_cache 5, conn_pool_exhaustion 5, deadlock 5, dependency_outage 5, error_storm 5, fork_storm 5, lock_contention 5, nagle_delayed_ack 5, priority_inversion 5, queue_backlog 5, resource_abuse 5, code_lock_across_io 4, data_exfiltration 4, code_serial_awaits 2, dns_delay 2 | 0 |
| 51_dev_delay | sockshop 5/5 | 0 | 26: anomaly_net 11, svc_net 10, net_bandwidth 5 | 0 |
| 52_dns_retry | sockshop 5/5 | 0 | 10: dns_delay 5, fd_exhaustion 5 | 0 |
| 53_slow_answers | sockshop 5/5 | 0 | 44: svc_cpu_cap 15, anomaly_cpu 5, noisy_neighbor 5, code_regex_backtrack 3, db_table_lock 3, net_bandwidth 3, slow_db 3, svc_mem_cap 3, anomaly_mem 2, rt_hog 2 | 0 |
| 54_breaker_cause | sockshop 0/5 | 0 | 2: conn_pool_exhaustion 1, port_exhaustion 1 | 0 |
| 55_paced_calls | sockshop 5/5 | 0 | 18: retry_storm 6, mem_cap 4, rt_hog 4, code_spin_loop 3, slow_reader 1 | 0 |
| 56_half_open | controlled 15/15, sockshop 5/5 | 0 | 8: svc_mem_cap 8 | 0 |
| 57_sync_rate | controlled 15/15 | 0 | 7: anomaly_disk 7 | 0 |
| 58_io_freeze | controlled 15/15 | 0 | 0: none | 0 |
| 59_accept_backlog | controlled 12/15 | 0 | 0: none | 0 |
| 60_crash_restarts | controlled 15/15 | 0 | 39: svc_mem_cap 7, code_zombie_procs 5, fd_exhaustion 5, anomaly_cpu 3, dns_delay 3, retry_storm 2, svc_net 2, anomaly_disk 1, code_fd_leak 1, code_lock_contended 1, code_rate_limit 1, conn_pool_exhaustion 1, deadlock 1, io_stall 1, lock_contention 1, noisy_neighbor 1, port_scan 1, slow_reader 1, code_spin_loop 1 | 0 |
| 61_gave_up | controlled 15/15 | 0 | 0: none | 0 |
| 62_gc_work | controlled 9/9 | 0 | 21: code_conn_churn 9, code_chatty_calls 5, svc_mem_cap 3, svc_net 3, retry_storm 1 | 0 |
| 63_db_waits | controlled 6/6 | 0 | 87: io_stall 15, data_exfiltration 10, conn_pool_exhaustion 8, db_table_lock 8, svc_mem_cap 7, dependency_outage 5, slow_client 5, anomaly_net 4, dns_delay 4, fd_exhaustion 3, rt_hog 3, cpu_weight 2, net_bandwidth 2, anomaly_disk 1, code_blocking_wait 1, code_ctxswitch_storm 1, code_event_loop_block 1, code_regex_backtrack 1, code_unbounded_cache 1, error_storm 1, lock_contention 1, login_bruteforce 1, net_latency 1, slow_query 1 | 0 |
| 64_hand_off | controlled 9/15 | 0 | 9: fsync_storm 2, mem_cap 2, anomaly_cpu 1, anomaly_disk 1, code_regex_backtrack 1, net_bandwidth 1, code_spin_loop 1 | 0 |
