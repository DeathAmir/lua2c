import pathlib
import sys

if len(sys.argv) != 4:
    raise SystemExit("usage: embed_native_module.py generated.c module_name open_function")

source_path = pathlib.Path(sys.argv[1])
module_name = sys.argv[2]
open_function = sys.argv[3]
source = source_path.read_text(encoding="utf-8")

declaration = f"extern int {open_function}(lua_State *L);"
registration = f"""    lua_getglobal(L, "package");
    lua_getfield(L, -1, "preload");
    lua_pushcfunction(L, {open_function});
    lua_setfield(L, -2, "{module_name}");
    lua_pop(L, 2);"""

if declaration in source or "LUA2C_STATIC_MODULE:" in source:
    raise SystemExit("module registration already exists")

anchor = "static int lc_pmain(lua_State * L) {"
if source.count(anchor) != 1:
    raise SystemExit("could not uniquely locate generated program entry point")

openlibs = "  luaL_openlibs(L);"
if source.count(openlibs) != 1:
    raise SystemExit("could not uniquely locate luaL_openlibs call")

source = source.replace(anchor, declaration + "\n\n" + anchor, 1)
source = source.replace(
    openlibs,
    openlibs + "\n\n    /* LUA2C_STATIC_MODULE: " + module_name + " */\n" + registration,
    1,
)
source_path.write_text(source, encoding="utf-8")
