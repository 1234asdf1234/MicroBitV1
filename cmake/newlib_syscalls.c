#include <errno.h>
#include <sys/types.h>

int _kill(pid_t pid, int sig)
{
    (void)pid;
    (void)sig;
    errno = ENOSYS;
    return -1;
}

pid_t _getpid(void)
{
    return 1;
}
