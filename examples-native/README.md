# Native C++ module example

This example translates a Lua program to C, automatically registers one or more
native modules in `package.preload`, compiles their C++ sources and links the
objects into the final executable.

The C++ module is not emitted as a separate shared library. On Windows the
runtime package contains exactly two application files: `native_module.exe`
and the Lua runtime DLL.

## Automatic build

Install Lua 5.1, a C/C++ toolchain, pkg-config and Python. Then run:

```sh
LUA_PATH="./lib/?.lua;;" python3 examples-native/build_native.py \
  examples-native/native_module.lua native_module \
  --module native_math=examples-native/native_math.cpp:luaopen_native_math
./native_module
```

On Windows, run the command from an MSYS2 UCRT64 shell. The build script
creates `native_module.exe` and copies the Lua 5.1 runtime as the Lua runtime DLL
beside it. The C++ standard libraries are linked statically.

## Adding another native module

Pass another `--module` argument using this format:

```
--module MODULE_NAME=path/to/module.cpp:luaopen_MODULE_NAME
```

The Lua code can then load it with `require("MODULE_NAME")`. Each module's
entry point is registered automatically in `package.preload` before the Lua
program starts.

## Example result

```text
NATIVE_MODULE_TEST_OK
```
