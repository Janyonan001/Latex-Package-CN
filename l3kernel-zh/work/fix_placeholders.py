import io, os, glob

work_root = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work"

# Files that were already merged and need placeholder translation
files_to_fix = [
    "l3fp-types.dtx", "l3fp-functions.dtx", "l3fp-assign.dtx",
    "l3fp-traps.dtx", "l3fp-round.dtx", "l3fp-convert.dtx",
    "l3fp-symbolic.dtx", "l3fp-random.dtx", "l3fp-logic.dtx",
    "l3fp-expo.dtx", "l3fp-extended.dtx"
]

# Placeholder translations
repls = [
    ("\\Arg{true code}", "\\Arg{真代码}"),
    ("\\Arg{false code}", "\\Arg{假代码}"),
    ("\\Arg{fp expr}", "\\Arg{浮点表达式}"),
    ("\\Arg{code}", "\\Arg{代码}"),
    ("\\Arg{package}", "\\Arg{宏包名}"),
    ("\\Arg{date}", "\\Arg{日期}"),
    ("\\Arg{version}", "\\Arg{版本}"),
    ("\\Arg{description}", "\\Arg{描述}"),
    ("\\Arg{name}", "\\Arg{名称}"),
    ("\\meta{fp expr}", "\\meta{浮点表达式}"),
    ("\\meta{relation}", "\\meta{关系}"),
    ("\\meta{code}", "\\meta{代码}"),
    ("\\meta{true code}", "\\meta{真代码}"),
    ("\\meta{false code}", "\\meta{假代码}"),
    ("\\meta{initial value}", "\\meta{初值}"),
    ("\\meta{step}", "\\meta{步长}"),
    ("\\meta{final value}", "\\meta{终值}"),
    ("\\meta{function}", "\\meta{函数}"),
    ("\\meta{value}", "\\meta{值}"),
    ("\\meta{identifier}", "\\meta{标识符}"),
    ("\\meta{vars}", "\\meta{变量}"),
    ("\\meta{style}", "\\meta{样式}"),
    ("\\meta{precision}", "\\meta{精度}"),
    ("\\meta{format specification}", "\\meta{格式说明}"),
    ("\\meta{sign}", "\\meta{符号}"),
    ("\\meta{significand}", "\\meta{尾数}"),
    ("\\meta{exponent}", "\\meta{指数}"),
    ("\\meta{operand}", "\\meta{操作数}"),
    ("\\meta{exception}", "\\meta{异常}"),
    ("\\meta{trap type}", "\\meta{陷阱类型}"),
    ("\\meta{floating point expression}", "\\meta{浮点数表达式}"),
    ("\\meta{fp~var}", "\\meta{浮点变量}"),
    ("\\meta{tl~var}", "\\meta{记号列表变量}"),
    ("\\meta{block}", "\\meta{块}"),
    ("\\meta{digit}", "\\meta{数字}"),
    ("\\meta{year}", "\\meta{年}"),
    ("\\meta{month}", "\\meta{月}"),
    ("\\meta{day}", "\\meta{日}"),
    ("\\meta{boolexpr}", "\\meta{布尔表达式}"),
    ("\\meta{boolean expression}", "\\meta{布尔表达式}"),
    ("\\meta{SVN info field}", "\\meta{SVN 信息字段}"),
]

for fname in files_to_fix:
    wdir = os.path.join(work_root, fname)
    if not os.path.isdir(wdir):
        print(f"SKIP {fname}: no work dir")
        continue
    # Find C*.txt files
    cfiles = sorted(glob.glob(os.path.join(wdir, "C*.txt")))
    if not cfiles:
        print(f"SKIP {fname}: no C*.txt")
        continue
    total_changes = 0
    for cf in cfiles:
        with io.open(cf, "r", encoding="utf-8") as fh:
            c = fh.read()
        orig = c
        for old, new in repls:
            c = c.replace(old, new)
        if c != orig:
            with io.open(cf, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(c)
            total_changes += 1
    print(f"{fname}: updated {total_changes} part files")
