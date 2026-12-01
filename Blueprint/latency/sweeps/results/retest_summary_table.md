| tool | own: fault runs found (by env) | own healthy/normal fired | false alarms (other problems) | no verdict |
|---|---|---|---|---|
| 36_cpu_runs | controlled 0/15, sockshop 10/10 | 0 | 36: svc_mem_cap 11, anomaly_mem 5, code_event_loop_block 5, code_serial_awaits 5, noisy_neighbor 4, anomaly_cpu 2, priority_inversion 2, slow_query 2 | 0 |
| 40_big_resends | sockshop 5/5 | 0 | 12: svc_net 5, data_exfiltration 4, anomaly_net 3 | 0 |
| 41_log_errors | sockshop 5/5 | 0 | 111: svc_mem_cap 16, error_storm 9, slow_db 8, anomaly_net 7, code_rate_limit 5, conn_pool_exhaustion 5, db_table_lock 5, dependency_outage 5, disk_full 5, dns_delay 5, dns_delay_jvm 5, fd_exhaustion 5, mtu_blackhole 5, net_bandwidth 5, pid_limit 5, port_exhaustion 5, slow_client 5, svc_cpu_cap 3, code_event_loop_block 1, cpu_starvation 1, lock_contention 1 | 0 |
| 42_new_programs | sockshop 5/5 | 0 | 21: svc_mem_cap 13, fd_exhaustion 5, dns_delay 2, disk_full 1 | 0 |
| 47_fd_growth | controlled 15/15, sockshop 5/5 | 0 | 0: none | 0 |
| 50_call_fanout | sockshop 5/5 | 0 | 0: none | 0 |
| 53_slow_answers | sockshop 5/5 | 0 | 44: svc_cpu_cap 15, anomaly_cpu 5, noisy_neighbor 5, code_regex_backtrack 3, db_table_lock 3, net_bandwidth 3, slow_db 3, svc_mem_cap 3, anomaly_mem 2, rt_hog 2 | 0 |
| 54_breaker_cause | sockshop 5/5 | 0 | 23: error_storm 8, conn_pool_exhaustion 5, mtu_blackhole 5, slow_db 3, port_exhaustion 2 | 0 |
| 55_paced_calls | sockshop 5/5 | 0 | 12: mem_cap 4, rt_hog 4, code_spin_loop 3, slow_reader 1 | 0 |
| 60_crash_restarts | controlled 15/15 | 0 | 0: none | 0 |
| 62_gc_work | controlled 9/9 | 0 | 21: code_conn_churn 9, code_chatty_calls 5, svc_mem_cap 3, svc_net 3, retry_storm 1 | 0 |
| 63_db_waits | controlled 6/6 | 0 | 0: none | 0 |
| 64_hand_off | controlled 9/15 | 0 | 0: none | 0 |
