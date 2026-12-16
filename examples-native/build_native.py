import argparse
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


def run(args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def output(args):
    return subprocess.check_output(args, text=True).strip()


def parse_module(value):
    try:
        name, rest = value.split("=", 1)
        source, entry = rest.rsplit(":", 1)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "module format must be NAME=SOURCE.cpp:luaopen_NAME"
        ) from exc
    if not name or not source or not entry:
        raise argparse.ArgumentTypeError("module fields cannot be empty")
    return name, pathlib.Path(source), entry


def main():
    parser = argparse.ArgumentParser(
        description="Translate Lua, register built-in native modules and link them automatically."
    )
    parser.add_argument("lua_source")
    parser.add_argument("output", help="output executable path without .exe")
    parser.add_argument("--module", action="append", type=parse_module, default=[])
    args = parser.parse_args()

    source = pathlib.Path(args.lua_source).resolve()
    output_path = pathlib.Path(args.output).resolve()
    if not source.is_file():
        parser.error(f"Lua source not found: {source}")
    for name, cpp_source, entry in args.module:
        if not cpp_source.is_file():
            parser.error(f"C++ source not found: {cpp_source}")

    is_windows = os.name == "nt" or "MSYSTEM" in os.environ or sys.platform.startswith(("win", "msys", "cygwin"))
    env = os.environ.copy()
    env.setdefault("LUA_PATH", "./lib/?.lua;;")
    lua = shutil.which("lua5.1") or shutil.which("lua")
    if not lua:
        raise SystemExit("Lua 5.1 executable not found")
    cc = shutil.which("gcc") or shutil.which("cc")
    cxx = shutil.which("g++") or shutil.which("c++")
    if not cc or not cxx:
        raise SystemExit("C and C++ compilers are required")

    cflags = shlex.split(output(["pkg-config", "--cflags", "lua5.1"]))
    libs = shlex.split(output(["pkg-config", "--libs", "lua5.1"]))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    exe = output_path.with_suffix(output_path.suffix + ".exe") if is_windows and output_path.suffix.lower() != ".exe" else output_path
    generated_c = output_path.with_suffix(".c")

    with tempfile.TemporaryDirectory(prefix="lua2c-native-") as temp:
        temp_path = pathlib.Path(temp)
        generated = subprocess.check_output(
            [lua, "lua2c.lua", str(source)], text=True, env=env
        )
        declarations = []
        registrations = []
        seen = set()
        for name, cpp_source, entry in args.module:
            if name in seen:
                raise SystemExit(f"duplicate native module: {name}")
            seen.add(name)
            declarations.append(f"extern int {entry}(lua_State *L);")
            registrations.append(
                '    lua_getglobal(L, "package");\n'
                '    lua_getfield(L, -1, "preload");\n'
                f'    lua_pushcfunction(L, {entry});\n'
                f'    lua_setfield(L, -2, "{name}");\n'
                '    lua_pop(L, 2);'
            )

        if args.module:
            entry_anchor = "static int lc_pmain(lua_State * L) {"
            openlibs_anchor = "  luaL_openlibs(L);"
            if generated.count(entry_anchor) != 1 or generated.count(openlibs_anchor) != 1:
                raise SystemExit("unsupported generated C layout: cannot register native modules")
            generated = generated.replace(
                entry_anchor, "\n".join(declarations) + "\n\n" + entry_anchor, 1
            )
            registration_block = "\n\n".join(registrations)
            generated = generated.replace(
                openlibs_anchor,
                openlibs_anchor + "\n\n" + registration_block,
                1,
            )

        generated_c.write_text(generated, encoding="utf-8")
        objects = []
        c_obj = temp_path / "lua_program.o"
        run([cc, "-O2", "-Wall", "-Wextra", "-c", str(generated_c), "-o", str(c_obj), *cflags])
        objects.append(str(c_obj))

        for index, (name, cpp_source, entry) in enumerate(args.module):
            obj = temp_path / f"native_{index}.o"
            run([cxx, "-O2", "-Wall", "-Wextra", "-c", str(cpp_source.resolve()), "-o", str(obj), *cflags])
            objects.append(str(obj))

        link_flags = ["-static-libgcc", "-static-libstdc++"] if is_windows else []
        run([cxx, *link_flags, "-o", str(exe), *objects, *libs])

        if is_windows:
            prefix = pathlib.Path(output(["pkg-config", "--variable=prefix", "lua5.1"]))
            bin_dir = prefix / "bin"
            dlls = sorted(
                p for p in bin_dir.glob("*.dll")
                if "lua" in p.name.lower() and "lua" in p.stem.lower()
            )
            if len(dlls) != 1:
                raise SystemExit(
                    f"expected exactly one Lua runtime DLL in {bin_dir}, found: "
                    + ", ".join(p.name for p in dlls)
                )
            imports = subprocess.check_output(["objdump", "-p", str(exe)], text=True)
            imported_lua = next(
                (name for name in re.findall(r"DLL Name: ([^\s]+)", imports)
                 if "lua" in name.lower() and name.lower().endswith(".dll")),
                None,
            )
            if not imported_lua:
                raise SystemExit("linked executable does not import a Lua runtime DLL")
            runtime = next(
                (p for p in bin_dir.glob("*.dll") if p.name.lower() == imported_lua.lower()),
                None,
            )
            if runtime is None:
                raise SystemExit(f"Lua import {imported_lua} not found in {bin_dir}")
            shutil.copy2(runtime, exe.parent / imported_lua)

    print(f"Built: {exe}")
    if is_windows:
        print(f"Lua runtime: {exe.parent / imported_lua}")


if __name__ == "__main__":
    main()
