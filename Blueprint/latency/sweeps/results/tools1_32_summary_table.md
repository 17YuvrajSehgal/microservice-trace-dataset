| tool | own: fault runs found (by env) | own healthy/normal fired | false alarms (other problems) | no verdict |
|---|---|---|---|---|
| 01_cap_check | controlled 15/15, sockshop 5/8, trainticket 2/8 | 0 | 17: rt_hog 9, noisy_neighbor 8 | 0 |
| 02_cpu_newcomer | sockshop 0/8, trainticket 0/8 | 0 | 10: anomaly_cpu 10 | 0 |
| 03_dep_lag | sockshop 11/11, trainticket 2/11 | 0 | 57: svc_net 10, retry_storm 9, error_storm 5, net_bandwidth 5, net_latency 5, net_reorder 5, anomaly_cpu 3, anomaly_net 3, mtu_blackhole 3, pid_limit 3, normal 2, svc_mem_cap 2, anomaly_disk 1, code_chatty_calls 1 | 0 |
| 04_mem_pressure | controlled 15/15, sockshop 0/8, trainticket 0/8 | 0 | 0: none | 0 |
| 05_net_loss | sockshop 5/5, trainticket 5/5 | 0 | 0: none | 0 |
| 05_net_loss_hostwide | sockshop 8/8, trainticket 8/8 | 0 | 0: none | 0 |
| 06_tcp_conns | sockshop 5/5, trainticket 5/5 | 0 | 6: slow_client 5, mtu_blackhole 1 | 0 |
| 11_futex_wait | controlled 11/24, sockshop 10/10, trainticket 10/10 | 1 | 27: resource_abuse 10, svc_cpu_cap 3, nagle_delayed_ack 2, normal 2, anomaly_cpu 1, anomaly_mem 1, code_large_payload 1, data_exfiltration 1, mtu_blackhole 1, port_scan 1, slow_db 1, svc_cpuset 1, svc_mem_cap 1, unexpected_exec 1 | 0 |
| 12_fd_pressure | sockshop 5/5, trainticket 5/5 | 0 | 14: slow_client 5, anomaly_net 3, code_event_loop_block 3, dns_delay 3 | 0 |
| 13_proc_spawn | sockshop 5/5, trainticket 5/5 | 0 | 9: code_zombie_procs 9 | 0 |
| 14_futex_hang | controlled 0/15, sockshop 5/5, trainticket 5/5 | 0 | 5: code_thread_leak 5 | 0 |
| 15_ns_silence | sockshop 10/10, trainticket 5/5 | 0 | 87: error_storm 13, fd_exhaustion 9, anomaly_net 5, conn_pool_exhaustion 5, data_exfiltration 5, fork_storm 5, lock_contention 5, mtu_blackhole 5, nagle_delayed_ack 5, priority_inversion 5, resource_abuse 5, svc_mem_cap 5, deadlock 4, disk_full 4, svc_cpu_cap 3, anomaly_mem 1, normal 1, slow_db 1, svc_net 1 | 0 |
| 16_blk_pressure | sockshop 5/5, trainticket 5/5 | 0 | 0: none | 0 |
| 17_loop_block | sockshop 10/10 | 0 | 0: none | 0 |
| 18_beacon | sockshop 5/5, trainticket 5/5 | 0 | 0: none | 0 |
| 19_egress | sockshop 5/5, trainticket 5/5 | 0 | 0: none | 0 |
| 20_ack_stall | sockshop 5/5, trainticket 5/5 | 0 | 0: none | 0 |
| 21_dns_retry | sockshop 8/10 | 0 | 0: none | 0 |
| 22_tcp_conns | sockshop 8/8, trainticket 8/8 | 0 | 0: none | 0 |
| 23_call_fanout | sockshop 0/6 | 0 | 0: none | 0 |
| 24_mem_growth | sockshop 5/5 | 0 | 0: none | 0 |
| 25_wait_cause | sockshop 13/13 | 0 | 25: slow_db 11, dns_delay_jvm 5, net_reorder 5, net_bandwidth 3, anomaly_mem 1 | 0 |
| 26_cpu_confine | sockshop 5/5 | 0 | 1: code_event_loop_block 1 | 0 |
| 27_new_errors | sockshop 5/5 | 0 | 0: none | 0 |
| 28_new_errors | sockshop 5/5 | 0 | 0: none | 0 |
| 29_new_errors | sockshop 5/5 | 0 | 0: none | 0 |
| 30_wait_cause | sockshop 13/13 | 0 | 25: slow_db 11, dns_delay_jvm 5, net_reorder 5, net_bandwidth 3, anomaly_mem 1 | 0 |
| 31_unanswered | sockshop 5/5 | 0 | 0: none | 0 |
| 32_dev_delay | sockshop 5/8 | 0 | 3: anomaly_net 3 | 0 |
