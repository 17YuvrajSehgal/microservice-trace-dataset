# stuck_call_child - the `child` setting of stuck_call: each client worker waits for a child process that sleeps
# for ever. Same family, same recipe; see ../stuck_call/problem.sh.
STUCK_KIND=child
# collect_batch.sh and build_all.sh read the next two lines from THIS file with sed, so they are repeated here
LANGS="c go java python node"
SHORT=svc
# shellcheck source=/dev/null
source "$V4/problems/stuck_call/problem.sh"
