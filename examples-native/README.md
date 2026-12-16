# Native C++ module example

This example demonstrates that lua2c can translate a Lua script that calls a
native C++ module. The C++ module is **not translated** by lua2c. It is built
separately as a Lua 5.1 shared module, then loaded by the generated executable
at runtime through Lua's `require`.

## Files

- `native_math.cpp`: native Lua C API module implemented in C++.
- `native_module.lua`: Lua script that imports and calls the module.

## Build and run on Ubuntu

Install the dependencies:

```sh
sudo apt-get update
sudo apt-get install -y lua5.1 liblua5.1-0-dev build-essential pkg-config
```

Build the native module:

```sh
g++ -O2 -Wall -Wextra -shared -fPIC \
  $(pkg-config --cflags lua5.1) \
  native_math.cpp -o native_math.so \
  $(pkg-config --libs lua5.1)
```

Translate the Lua program and compile the generated C:

```sh
LUA_PATH="../lib/?.lua;;" lua5.1 ../lua2c.lua native_module.lua > native_module.c
cc -O2 -Wall -Wextra native_module.c -o native_module \
  $(pkg-config --cflags --libs lua5.1)
```

Run it with the module directory in Lua's C module search path:

```sh
LUA_CPATH="./?.so;;" ./native_module
```

Expected final line:

```text
NATIVE_MODULE_TEST_OK
```

The generated executable still embeds/uses the Lua 5.1 runtime. The C++
module remains a separate shared library and is loaded dynamically; lua2c
translates the Lua caller, not the C++ implementation.
