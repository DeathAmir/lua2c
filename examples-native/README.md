# Native C++ module example

This example demonstrates a Lua script calling a C++ module that is linked
directly into the generated executable. No `.so` or `.dll` for the module is
built or needed at runtime.

## Files

- `native_math.cpp`: C++ implementation using the Lua 5.1 C API.
- `native_module.lua`: Lua caller using `require("native_math")`.
- `embed_native_module.py`: adds the module's `luaopen` function to
  `package.preload` in the generated C program.

## Build on Linux

Install Lua 5.1 and a C/C++ toolchain:

```sh
sudo apt-get update
sudo apt-get install -y lua5.1 liblua5.1-0-dev build-essential pkg-config python3
```

Generate C and register the built-in module:

```sh
LUA_PATH="./lib/?.lua;;" lua5.1 lua2c.lua examples-native/native_module.lua > native_module.c
python3 examples-native/embed_native_module.py native_module.c native_math luaopen_native_math
```

Compile both translation units and link them into one executable:

```sh
gcc -O2 -c native_module.c -o native_module.o $(pkg-config --cflags lua5.1)
g++ -O2 -c examples-native/native_math.cpp -o native_math.o $(pkg-config --cflags lua5.1)
g++ -o native_module native_module.o native_math.o $(pkg-config --libs lua5.1)
./native_module
```

## Build on Windows with MSYS2 UCRT64

Install `mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-lua51`,
`mingw-w64-ucrt-x86_64-pkgconf`, and Python. Run the same generation and compile
commands in an MSYS2 UCRT64 shell, changing the output name to
`native_module.exe`.

The C++ object is linked into the executable. The Lua 5.1 runtime is still a
separate dependency unless it is also statically linked or distributed with
the application. The native C++ module itself is not a runtime shared-library
dependency.

Expected final line:

```text
NATIVE_MODULE_TEST_OK
```
