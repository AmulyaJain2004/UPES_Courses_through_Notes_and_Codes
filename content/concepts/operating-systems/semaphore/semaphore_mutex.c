#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>

static sem_t mutex;
static long count = 0;

static void *add_many(void *arg) {
    (void)arg;
    for (int i = 0; i < 1000000; i++) {
        sem_wait(&mutex);    /* entry section */
        count = count + 1;   /* critical section */
        sem_post(&mutex);    /* exit section */
    }
    return NULL;
}

int main(void) {
    pthread_t a, b;
    sem_init(&mutex, 0, 1);  /* binary semaphore: starts at 1 */
    pthread_create(&a, NULL, add_many, NULL);
    pthread_create(&b, NULL, add_many, NULL);
    pthread_join(a, NULL);
    pthread_join(b, NULL);
    printf("%ld\n", count);  /* always 2000000 */
    sem_destroy(&mutex);
    return 0;
}
