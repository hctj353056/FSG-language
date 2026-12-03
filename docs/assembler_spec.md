# FSG 旧版汇编语法

> 范围：`examples/legacy/` 与旧工具链。  
> 当前高级语法见 `语法探索样例-01.md`。

## 1. 行结构

```ebnf
Program     = {Line} ;
Line        = Directive | Label | Instruction | Comment | EmptyLine ;
Label       = Identifier, ":" ;
Instruction = Mnemonic, [Operand, {",", Operand}] ;
Comment     = ";", {Character} ;
Operand     = Register | Number | Identifier | Address | String ;
Register    = "R0" | "R1" | "R2" | "R3"
            | "R4" | "R5" | "R6" | "R7" ;
Address     = Number | Identifier | "[", (Number | Identifier | Register), "]" ;
```

指令按行书写，分号后开始注释。完整样板见 `examples/legacy/汇编语法示例.fsg`。

## 2. 数字与字符串

- 十进制：可带正负号。
- 前缀：`0x` 十六进制、`0b` 二进制、`0o` 八进制。
- 字符串用于 `.STR` 或 `DB`；转义支持取决于具体编译器，不能跨工具假定为统一规则。

## 3. 段与符号

```ebnf
Section = ".SECTION", (".text" | ".rodata" | ".data") ;
Global  = ".GLOBAL", Identifier ;
String  = ".STR", QuotedString ;
Words   = ".DW", Number, {",", Number} ;
```

旧示例还出现 `.RODATA`、`.DATA`、`DB` 和 `.全局`。这些形式并非 `simple_vm.py` 汇编器统一支持的子集，使用前必须确认目标工具。

## 4. 指令形式

指令语义与操作码以 `vm_instruction_set.md` 为唯一入口。常用形式：

```text
LOADIMM R0, 42
MOV R0, R1
ADD R2, R0, R1
CMP R0, R1
JMP label
CALL function
PRINT R0
PRINTS message
HALT
```

寄存器算术形式与立即数扩展形式不能混为一谈；后者在当前 VM 中并未完整实现。

## 5. 标签与地址

- `name:` 定义标签；指令中的 `name` 引用标签。
- 前向与后向引用需要两遍扫描或等价解析机制。
- `LOAD`、`STORE` 使用地址操作数；间接寻址的实际支持需按 VM 验证。
- 标签不能重复定义，未定义引用应报错。

## 6. 错误类别

- 未知指令、参数数量错误、无效寄存器或数字。
- 重复标签、未定义标签、无效段。
- 目标工具不接受所选伪指令或操作数形式。

最小编译器要求见 `min_compiler_spec.md`。
