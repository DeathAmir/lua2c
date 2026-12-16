local native = require("native_math")

local a = 19
local b = 23

local sum = native.add(a, b)
local product = native.multiply(a, b)

print("Native module:", native.version())
print("add:", a, "+", b, "=", sum)
print("multiply:", a, "*", b, "=", product)

assert(sum == 42)
assert(product == 437)

print("NATIVE_MODULE_TEST_OK")
