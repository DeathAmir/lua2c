extern "C" {
#include <lua.h>
#include <lauxlib.h>
}

static int native_add(lua_State *L)
{
    const lua_Number a = luaL_checknumber(L, 1);
    const lua_Number b = luaL_checknumber(L, 2);
    lua_pushnumber(L, a + b);
    return 1;
}

static int native_multiply(lua_State *L)
{
    const lua_Number a = luaL_checknumber(L, 1);
    const lua_Number b = luaL_checknumber(L, 2);
    lua_pushnumber(L, a * b);
    return 1;
}

static int native_version(lua_State *L)
{
    lua_pushliteral(L, "lua2c native C++ module 1.0");
    return 1;
}

static const luaL_Reg native_math_functions[] = {
    {"add", native_add},
    {"multiply", native_multiply},
    {"version", native_version},
    {NULL, NULL}
};

extern "C" int luaopen_native_math(lua_State *L)
{
    luaL_register(L, "native_math", native_math_functions);
    return 1;
}
