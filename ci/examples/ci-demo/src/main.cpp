#include <vector>

template <typename T>
T add(T a, T b) { return a + b; }

int use() {
    std::vector<int> values;
    return add(1, 2);
}
