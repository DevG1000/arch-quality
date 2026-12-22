#include <memory>
void f(){std::auto_ptr<int> p(new int(1));}
#if 0
int dead_function() { return 42; }
#endif
