#include <time.h>
#include <caml/mlvalues.h>
#include <caml/alloc.h>
CAMLprim value clock_ns(value unit) {
  struct timespec t;
  clock_gettime(CLOCK_MONOTONIC, &t);
  return Val_long(t.tv_sec * 1000000000L + t.tv_nsec);
}
