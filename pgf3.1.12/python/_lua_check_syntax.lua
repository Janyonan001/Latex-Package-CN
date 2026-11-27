-- Lua 语法校验脚本：texlua check_syntax.lua <file>...
-- 用法: & 'C:\texlive\2026\bin\windows\texlua.exe' 'F:\pgf\_lua_check_syntax.lua' <绝对路径>
-- 对每个文件执行 loadfile 语法检查，失败时打印错误并退出码 1
local failed = 0
for i = 1, #arg do
  local f, e = loadfile(arg[i])
  if not f then
    print("SYNTAX ERROR in " .. arg[i] .. ": " .. tostring(e))
    failed = 1
  else
    print("OK " .. arg[i])
  end
end
os.exit(failed)
